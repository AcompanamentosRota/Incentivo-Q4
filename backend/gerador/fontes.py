"""
fontes.py — Consulta o Datasphere e normaliza as linhas em tipos.Dados.

Mesmas consultas e regras de volume do projeto "Desempenho de Rotas" da TI, só com os agrupadores dos
produtos desta API (M.PRODUTOS). Todas analíticas (o $select de dimensões é o groupby), em paralelo:

  calendario  AM_BND_MTR_CALENDARIO_DATA_ATUAL  dias úteis do mês / dia útil de hoje
  base        AM_BND_BASE_CLIENTE               clientes ativos: rota, supervisor, vendedor, gerência
  vol_real    AM_FAT_BND_ANALISE_META           rota x cliente x agrupador x NF_STATUS (uma consulta por
                                                gerência): Vol Real = FX_VOL_PADRAO_FAT com status do SAC;
                                                clientes em rotas EV* também pela gerência comercial
  clientes    AM_FAT_BND_ANALISE_META           rota x cliente x agrupador: META_NEG do cliente no mês e
                                                volume dos pedidos de hoje (só 'Inc. e Exp.')
  online      AM_FAT_BND_ANALISE_META           rota da meta x cliente x agrupador da meta: pedidos de hoje
                                                pela chave da meta (só nos meses de M.real_pela_meta)

Chave do Real e do Online (_chaves): a partir de M.REAL_PELA_META_DESDE, mês, agrupador e rota da META, como a story
do SAC; antes, os do faturamento (ANOMES_REF, DS_AGRUPADOR_Agrupador_Prod e a rota do cliente). Desde 16/11/2026 a
constante é o 1º mês do trimestre (202610), então TODO o Q4 sai pela chave da meta; o mecanismo continua aqui para o
caso de um mês futuro precisar de outro corte.
  metas       AM_FAT_BND_ANALISE_META           rota da meta x agrupador: META_VOLUME (meta da rota)
  meta_neg    AM_FAT_BND_ANALISE_META           rota x agrupador: META_NEG do mês e da parte restante
  meta_dia    AM_FAT_BND_ANALISE_META           rota da meta x agrupador: META_RECUPERAVEL_ROTA de hoje
  agrupadores AM_FAT_BND_ANALISE_META           agrupador x rota da meta, todos os agrupadores: META_VOLUME (sugestões
                                                do painel para incluir agrupadores extras)
  cobertura   AM_FAT_BND_ANALISE_META           rota da meta x agrupador: META_COBERTURA; rota x cliente x agrupador
                                                (uma consulta por gerência): FX_COBERTURA_REALIZADO (cliente coberto)
                                                e, na consulta do online, FX_COBERTURA_WF_ONLINE (coberto hoje)

Cobertura: cada cliente vale 0 ou 1 por agrupador, então a do produto é a quantidade de clientes cobertos (soma entre
clientes e rotas; nunca entre produtos). Sem as colunas no modelo, a cobertura fica fora (null na API), com aviso.

DATA_MOVIMENTO só aparece no $filter, nunca no groupby (por dia a consulta fica lenta demais).
"""
from __future__ import annotations

import logging
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import date, datetime, timedelta

from . import calendario as calmod
from . import exclusoes
from . import mapeamento as M
from . import modelo
from .consulta import Consulta, e, eq, ne, ou
from .mapeamento import ColBase as B, ColCalendario as CC, ColMeta as CM
from .texto import inteiro, limpar, normalizar, numero
from .tipos import Calendario, Cliente, Dados, VolumeRota

log = logging.getLogger(__name__)


class ErroMapeamento(Exception):
    """Coluna esperada não existe no modelo do Datasphere (ajuste gerador/mapeamento.py)."""


def _colunas(cons: Consulta, objeto: str, obrigatorias: list[str], opcionais: list[str] = ()) -> list[str]:
    existentes = set(cons.colunas(objeto))
    faltando = [c for c in obrigatorias if c not in existentes]
    if faltando:
        raise ErroMapeamento(f"{objeto}: colunas não encontradas no $metadata: {', '.join(faltando)}. "
                             f"Ajuste gerador/mapeamento.py.")
    sem = [c for c in opcionais if c not in existentes]
    if sem:
        log.warning("%s: colunas opcionais ausentes (ignoradas): %s", objeto, ", ".join(sem))
    return list(dict.fromkeys(list(obrigatorias) + [c for c in opcionais if c in existentes]))


def _vazio(valor: object) -> bool:
    return normalizar(valor) in ("", "--", "#", "0", "NAO ATRIBUIDO", "NOT ASSIGNED", "INDETERMINADO")


def _rota(valor: object) -> str:
    return limpar(valor).upper()


def _somar(d: dict, chave, valor: float) -> None:
    d[chave] = d.get(chave, 0.0) + valor


def _por_gerencia(obj: str, sel: list[str], filtro: str | None, gcs_originais: list[str], rota: str | None,
                  outras: bool = False) -> dict:
    """Uma consulta por gerência (rodam em paralelo; cada uma bem menor que a consulta inteira).

    `outras`: mais uma consulta com os clientes de fora dessas gerências. Pela chave da meta, a venda de um cliente de
    outra gerência pode cair numa rota da meta da base, e o SAC a conta.
    """
    if rota or not gcs_originais:
        return {"todas": (obj, sel, filtro)}
    partes = {g: (obj, sel, e(filtro, eq(CM.GC, g))) for g in gcs_originais}
    if outras:
        partes["outras"] = (obj, sel, e(filtro, " and ".join(ne(CM.GC, g) for g in gcs_originais)))
    return partes


def _chaves(anomes: str) -> tuple[str, str, str]:
    """(mês, agrupador, rota) do Real e do Online: os da meta a partir de M.REAL_PELA_META_DESDE (como o SAC)."""
    if M.real_pela_meta(anomes):
        return CM.META_ANOMES, CM.META_AGRUPADOR, CM.META_ROTA
    return CM.ANOMES, CM.AGRUPADOR, CM.ROTA


# ------------------------------------------------------------------ calendário
def carregar_calendario(cons: Consulta, hoje: date) -> tuple[Calendario, list[dict]]:
    linhas: list[dict] = []
    try:
        linhas = cons.linhas(M.OBJ_CALENDARIO, [CC.DATA, CC.DIAS_UTEIS_MES, CC.DIA_UTIL, CC.DIAS_RESTANTES])
        cal = calmod.do_datasphere(linhas, hoje)
        if cal:
            return cal, linhas
        log.warning("Calendário do Datasphere sem linha para %s; usando cálculo local.", hoje)
    except Exception as erro:   # noqa: BLE001 - qualquer falha cai no plano B
        log.warning("Calendário do Datasphere indisponível (%s); usando cálculo local.", erro)
    return calmod.calcular_local(hoje), linhas


# ------------------------------------------------------------------ base de clientes
def carregar_clientes(cons: Consulta, rota: str | None = None) -> tuple[list[Cliente], list[str]]:
    """Clientes ativos + valores originais de GC presentes (dividem as consultas por gerência)."""
    sel = _colunas(cons, M.OBJ_BASE_CLIENTE,
                   [B.ROTA, B.CLIENTE, B.NOME, B.GC, B.SUPERVISOR, B.NOME_SUPERVISOR, B.VENDEDOR, B.QUANTIDADE],
                   [B.SEGMENTO])
    filtro = e(M.FILTRO_BASE_CLIENTE, ou(B.GC, M.GC_ORIGEM), eq(B.ROTA, rota) if rota else None)
    clientes, gcs, ignorados = [], set(), defaultdict(int)
    for l in cons.linhas(M.OBJ_BASE_CLIENTE, sel, filtro):
        pv, r, sv = inteiro(l.get(B.CLIENTE)), _rota(l.get(B.ROTA)), M.codigo_sv(l.get(B.SUPERVISOR))
        motivo = ("sem PV" if pv is None else "rota vazia ou eventual (EV*)" if not M.rota_valida(r)
                  else "supervisor de balcão ou fora do padrão" if not M.sv_valido(sv) else None)
        if motivo:
            ignorados[motivo] += 1
            continue
        gcs.add(str(l.get(B.GC) or ""))
        clientes.append(Cliente(
            pv=pv, nome=limpar(l.get(B.NOME)).upper(), rota=r, gc=M.gc_do_sv(sv), sv=sv,
            nome_sv=limpar(l.get(B.NOME_SUPERVISOR)).upper(), vendedor=limpar(l.get(B.VENDEDOR)).upper(),
            segmento="" if _vazio(l.get(B.SEGMENTO)) else limpar(l.get(B.SEGMENTO))))
    log.info("Base de clientes: %d clientes em %d rotas (ignoradas: %s)",
             len(clientes), len({c.rota for c in clientes}), dict(ignorados) or "nenhuma")
    return clientes, sorted(g for g in gcs if g)


# ------------------------------------------------------------------ Vol Real
def _sigla_gc(valor: object) -> str | None:
    g = M.codigo_gc(valor)
    return g if g in M.GC_NOMES else None


def _filtro_sem_as_notas(entradas: list[dict], col_rota: str, col_ag: str) -> str | None:
    """Cláusulas que TIRAM da consulta as linhas declaradas em gerador/exclusoes.py.

    É a lei de De Morgan de NOT(nota E rota E agrupador): a linha sai no servidor, então o $select (o groupby)
    continua o mesmo de sempre e nenhum outro número se mexe — nem no último bit da soma. None sem entradas.
    """
    if not entradas:
        return None
    return e(*[f"({ne(CM.NF, x['nf'])} or {ne(col_rota, x['rota'])} or {ne(col_ag, x['agrupador'])})"
               for x in entradas])


def _filtro_so_as_notas(entradas: list[dict], col_rota: str, col_ag: str) -> str:
    """Cláusula que deixa SÓ as linhas declaradas (a consulta estreita que mede quanto saiu)."""
    return "(" + " or ".join(f"({eq(CM.NF, x['nf'])} and {eq(col_rota, x['rota'])} and {eq(col_ag, x['agrupador'])})"
                             for x in entradas) + ")"


def carregar_excluidas(cons: Consulta, anomes: str, entradas: list[dict], rota: str | None = None):
    """Mede, numa consulta estreita, as linhas que o $filter do Vol Real deixou de fora.

    Devolve (aplicadas, tirados): `aplicadas` é o resultado por entrada (gerador/exclusoes.aplicadas), usado pela
    conferência de P4 e pelo bloco publicado; `tirados` é {(rota, pv, produto)} dos clientes que perderam volume,
    para a cobertura deles cair quando não sobrar nada daquele produto no mês.
    """
    col_mes, col_ag, col_rota = _chaves(anomes)
    sel = [col_rota, CM.CLIENTE, col_ag, CM.NF, CM.NF_STATUS, CM.VOL_MES]
    filtro = e(eq(col_mes, anomes), _filtro_so_as_notas(entradas, col_rota, col_ag),
               eq(col_rota, rota) if rota else None)
    linhas = [l for l in cons.linhas(M.OBJ_META, sel, filtro) if M.status_nf_real(l.get(CM.NF_STATUS))]
    achados = exclusoes.total_por_entrada(linhas, anomes, col_rota, col_ag, CM.NF, CM.VOL_MES, entradas)
    tirados = set()
    for l in linhas:
        if exclusoes.entrada_da_linha(anomes, l.get(col_rota), l.get(col_ag), l.get(CM.NF), entradas) is None:
            continue
        r, pv, k = _rota(l.get(col_rota)), inteiro(l.get(CM.CLIENTE)), M.produto_do_agrupador(l.get(col_ag))
        if r and pv is not None and k:
            tirados.add((r, pv, k))
    return exclusoes.aplicadas(achados, anomes, entradas), tirados


def carregar_volume_real(cons: Consulta, anomes: str, gcs_originais: list[str], rota: str | None):
    """(real {rota: {prod: v}}, real_cliente {rota: {pv: {prod: v}}}, eventuais {gc: {prod: v}},
    exclusoes [...], sem_real {(rota, pv, prod)}).

    Pela chave da meta (M.real_pela_meta), a rota é a da meta: a venda vai para a rota dona da meta, como no SAC.

    Exclusões (gerador/exclusoes.py): nos meses com nota declarada fora do fechamento, a linha sai no **$filter**,
    antes de qualquer soma — rota, supervisão, gerência e empresa saem todas sem ela —, e uma consulta estreita à
    parte mede quanto saiu. O groupby não muda, então nenhum outro número se mexe. Mês sem entrada nenhuma: a
    consulta é exatamente a de antes. `sem_real` traz os (rota, pv, produto) que ficaram sem nenhum volume por
    causa da exclusão, para a cobertura cair junto.
    """
    obj = M.OBJ_META
    col_mes, col_ag, col_rota = _chaves(anomes)
    sel = _colunas(cons, obj, [col_rota, CM.CLIENTE, col_ag, CM.NF_STATUS, CM.VOL_MES], [CM.GC_COMERCIAL])
    declaradas = exclusoes.do_mes(anomes)
    entradas = declaradas
    # a coluna da nota não é obrigatória de propósito: se o modelo deixar de trazê-la, a rodada não cai — a
    # exclusão simplesmente não acontece e exclusoes.conferir acusa "saiu menos que o declarado"
    if declaradas and CM.NF not in cons.colunas(obj):
        log.error("%s não existe no modelo: a(s) %d exclusão(ões) declarada(s) para %s NÃO foi(ram) aplicada(s).",
                  CM.NF, len(declaradas), anomes)
        entradas = []
    filtro = e(eq(col_mes, anomes), ou(col_ag, M.AGRUPADORES_CONSULTA), M.FILTRO_PEDIDOS_ONLINE,
               _filtro_sem_as_notas(entradas, col_rota, col_ag), eq(col_rota, rota) if rota else None)
    partes = _por_gerencia(obj, sel, filtro, gcs_originais, rota, outras=M.real_pela_meta(anomes))
    linhas = [l for ls in cons.em_paralelo(partes).values() for l in ls]
    real: dict = defaultdict(dict)
    real_cli: dict = defaultdict(lambda: defaultdict(dict))
    eventuais: dict = defaultdict(dict)
    status_fora: dict = defaultdict(float)
    for l in linhas:
        r, pv, k = _rota(l.get(col_rota)), inteiro(l.get(CM.CLIENTE)), M.produto_do_agrupador(l.get(col_ag))
        vol, status = numero(l.get(CM.VOL_MES)), l.get(CM.NF_STATUS)
        if not r or not k:
            continue
        if not M.status_nf_real(status):
            status_fora[limpar(status)] += vol
            continue
        _somar(real[r], k, vol)
        if pv is not None:
            _somar(real_cli[r][pv], k, vol)
        if M.rota_eventual(r) and CM.GC_COMERCIAL in sel:
            gc = _sigla_gc(l.get(CM.GC_COMERCIAL))
            if gc:
                _somar(eventuais[gc], k, vol)
    log.info("Vol Real: %d linhas, %d rotas; status fora do Vol Real: %s", len(linhas), len(real),
             {s: round(v, 1) for s, v in status_fora.items()} or "nenhum")
    if linhas and not real:
        log.error("Nenhum NF_STATUS bateu com %s. Ajuste M.STATUS_NF_REAL.", M.STATUS_NF_REAL)
    aplicadas, tirados = [], set()
    if declaradas:
        aplicadas, tirados = (carregar_excluidas(cons, anomes, entradas, rota) if entradas
                              else (exclusoes.aplicadas({}, anomes, declaradas), set()))
        for a in aplicadas:
            log.warning("Exclusão de volume %s/%s: %d linha(s), %.2f tiradas do Real (declarado %.2f) — %s",
                        a["rota"], a["agrupador"], a["linhas"], a["volume"], a["esperado"], a["motivo"])
    # cliente que ficou sem nenhum volume do produto: a cobertura dele naquele produto cai junto
    sem_real = {(r, pv, k) for r, pv, k in tirados if real_cli.get(r, {}).get(pv, {}).get(k, 0.0) <= 0}
    return dict(real), {r: dict(v) for r, v in real_cli.items()}, dict(eventuais), aplicadas, sem_real


# ------------------------------------------------------------------ meta por cliente e pedidos de hoje
def carregar_clientes_meta_online(cons: Consulta, anomes: str, gcs_originais: list[str], rota: str | None,
                                  com_online: bool):
    """(meta_cli {rota: {pv: {prod: META_NEG}}}, online {rota: {prod: v}}, online_cli {rota: {pv: {prod: v}}})."""
    obj = M.OBJ_META
    sel = _colunas(cons, obj, [CM.ROTA, CM.CLIENTE, CM.AGRUPADOR, CM.META_NEG], [CM.VOL_ONLINE])
    _colunas(cons, obj, [CM.FONTE, CM.SITUACAO_PEDIDO])   # só confere: entram no $filter
    filtro = e(eq(CM.ANOMES, anomes), ou(CM.AGRUPADOR, M.AGRUPADORES_CONSULTA), M.FILTRO_PEDIDOS_ONLINE,
               eq(CM.ROTA, rota) if rota else None)
    linhas = [l for ls in cons.em_paralelo(_por_gerencia(obj, sel, filtro, gcs_originais, rota)).values() for l in ls]
    meta_cli: dict = defaultdict(lambda: defaultdict(dict))
    online: dict = defaultdict(dict)
    online_cli: dict = defaultdict(lambda: defaultdict(dict))
    for l in linhas:
        r, pv, k = _rota(l.get(CM.ROTA)), inteiro(l.get(CM.CLIENTE)), M.produto_do_agrupador(l.get(CM.AGRUPADOR))
        if not r or pv is None or not k:
            continue
        if l.get(CM.META_NEG) not in (None, ""):
            _somar(meta_cli[r][pv], k, numero(l.get(CM.META_NEG)))
        vol_on = numero(l.get(CM.VOL_ONLINE))
        if com_online and vol_on:
            _somar(online[r], k, vol_on)
            _somar(online_cli[r][pv], k, vol_on)
    log.info("Clientes: %d linhas; pedidos de hoje em %d rotas", len(linhas), len(online))
    return ({r: dict(v) for r, v in meta_cli.items()}, dict(online) if com_online else None,
            {r: dict(v) for r, v in online_cli.items()})


def carregar_online_pela_meta(cons: Consulta, anomes: str, gcs_originais: list[str], rota: str | None):
    """(online {rota: {prod: v}}, online_cli {rota: {pv: {prod: v}}}, cob_hoje {rota: {pv: {prod}}} ou None) pela chave e
    pela rota da meta, como o SAC. cob_hoje: clientes cobertos hoje (pedido válido de quem ainda não estava coberto no
    mês), na mesma consulta; None se a coluna não existir no modelo."""
    obj = M.OBJ_META
    col_mes, col_ag, col_rota = _chaves(anomes)
    sel = _colunas(cons, obj, [col_rota, CM.CLIENTE, col_ag, CM.VOL_ONLINE], [CM.COB_ONLINE])
    filtro = e(eq(col_mes, anomes), ou(col_ag, M.AGRUPADORES_CONSULTA), M.FILTRO_PEDIDOS_ONLINE,
               eq(col_rota, rota) if rota else None)
    partes = _por_gerencia(obj, sel, filtro, gcs_originais, rota, outras=True)
    linhas = [l for ls in cons.em_paralelo(partes).values() for l in ls]
    online: dict = defaultdict(dict)
    online_cli: dict = defaultdict(lambda: defaultdict(dict))
    cob_hoje: dict = defaultdict(lambda: defaultdict(set))
    for l in linhas:
        r, pv, k = _rota(l.get(col_rota)), inteiro(l.get(CM.CLIENTE)), M.produto_do_agrupador(l.get(col_ag))
        if not r or pv is None or not k:
            continue
        if numero(l.get(CM.COB_ONLINE)) > 0:
            cob_hoje[r][pv].add(k)
        vol_on = numero(l.get(CM.VOL_ONLINE))
        if not vol_on:
            continue
        _somar(online[r], k, vol_on)
        _somar(online_cli[r][pv], k, vol_on)
    log.info("Pedidos de hoje pela rota da meta: %d linhas, %d rotas", len(linhas), len(online))
    return (dict(online), {r: dict(v) for r, v in online_cli.items()},
            {r: dict(v) for r, v in cob_hoje.items()} if CM.COB_ONLINE in sel else None)


# ------------------------------------------------------------------ cobertura (clientes que compraram)
def _sem_colunas(cons: Consulta, colunas: list[str]) -> list[str]:
    existentes = set(cons.colunas(M.OBJ_META))
    return [c for c in colunas if c not in existentes]


def carregar_cobertura_meta(cons: Consulta, anomes: str, rota: str | None) -> dict | None:
    """META_COBERTURA {rota: {prod: meta}}, com a mesma conta da META_VOLUME: o maior valor por rota x agrupador (as
    linhas repetem), somado no produto. None se a coluna não existir no modelo."""
    if faltam := _sem_colunas(cons, [CM.META_COBERTURA]):
        log.warning("%s não existe no $metadata: cobertura fora da API.", ", ".join(faltam))
        return None
    linhas = cons.linhas(M.OBJ_META, [CM.META_ROTA, CM.META_AGRUPADOR, CM.META_COBERTURA],
                         e(eq(CM.META_ANOMES, anomes), ou(CM.META_AGRUPADOR, M.AGRUPADORES_CONSULTA),
                           eq(CM.META_ROTA, rota) if rota else None))
    por_ag: dict = defaultdict(dict)
    for l in linhas:
        r, ag = _rota(l.get(CM.META_ROTA)), normalizar(l.get(CM.META_AGRUPADOR))
        if r and M.produto_do_agrupador(ag) and l.get(CM.META_COBERTURA) not in (None, ""):
            por_ag[r][ag] = max(por_ag[r].get(ag, 0.0), numero(l.get(CM.META_COBERTURA)))
    metas: dict = defaultdict(dict)
    for r, ags in por_ag.items():
        for ag, v in ags.items():
            if v > 0:
                _somar(metas[r], M.produto_do_agrupador(ag), v)
    log.info("META_COBERTURA em %d rotas", len(metas))
    return dict(metas)


def carregar_cobertura_real(cons: Consulta, anomes: str, gcs_originais: list[str], rota: str | None) -> dict | None:
    """Clientes cobertos no mês {rota: {pv: {prod}}} (FX_COBERTURA_REALIZADO > 0), pela mesma chave e rota do Real.
    Sem NF_STATUS no groupby: a medida já conta cada cliente uma vez (separada por status, contaria duas)."""
    if faltam := _sem_colunas(cons, [CM.COB_REAL]):
        log.warning("%s não existe no $metadata: cobertura fora da API.", ", ".join(faltam))
        return None
    col_mes, col_ag, col_rota = _chaves(anomes)
    sel = [col_rota, CM.CLIENTE, col_ag, CM.COB_REAL]
    filtro = e(eq(col_mes, anomes), ou(col_ag, M.AGRUPADORES_CONSULTA), eq(col_rota, rota) if rota else None)
    partes = _por_gerencia(M.OBJ_META, sel, filtro, gcs_originais, rota, outras=M.real_pela_meta(anomes))
    cob: dict = defaultdict(lambda: defaultdict(set))
    for ls in cons.em_paralelo(partes).values():
        for l in ls:
            r, pv, k = _rota(l.get(col_rota)), inteiro(l.get(CM.CLIENTE)), M.produto_do_agrupador(l.get(col_ag))
            if r and pv is not None and k and numero(l.get(CM.COB_REAL)) > 0:
                cob[r][pv].add(k)
    log.info("Cobertura: %d clientes cobertos em %d rotas", sum(len(v) for v in cob.values()), len(cob))
    return {r: dict(v) for r, v in cob.items()}


# ------------------------------------------------------------------ metas da rota e curva da META_NEG
def ultimo_dia(d: date) -> date:
    return (date(d.year, d.month, 28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)


def literal_data(cons: Consulta, d: date) -> str:
    """Literal OData de DATA_MOVIMENTO para `d`, pelo tipo do $metadata (mesma regra da TI)."""
    tipo = cons.tipo(M.OBJ_META, CM.DATA) if hasattr(cons, "tipo") else None
    if tipo and "String" not in tipo:
        return f"{d.isoformat()}T00:00:00Z" if "DateTime" in tipo else d.isoformat()
    formato = getattr(cons, "_formato_data", None)
    if formato is None:
        amostra = cons.linhas(M.OBJ_META, [CM.DATA, CM.VOL_MES],
                              e(eq(CM.ANOMES, d.strftime("%Y%m")), ou(CM.AGRUPADOR, M.AGRUPADORES_CONSULTA)), top=1)
        bruto = limpar(amostra[0].get(CM.DATA)) if amostra else ""
        formato = "%Y%m%d" if len(bruto) == 8 and bruto.isdigit() else "%Y-%m-%d"
        cons._formato_data = formato
    return "'" + d.strftime(formato) + "'"


def filtro_restante(cons: Consulta, hoje: date) -> str:
    return f"{CM.DATA} ge {literal_data(cons, hoje)} and {CM.DATA} le {literal_data(cons, ultimo_dia(hoje))}"


def filtro_hoje(cons: Consulta, hoje: date) -> str:
    return f"{CM.DATA} eq {literal_data(cons, hoje)}"


def _por_rota(cons: Consulta, medida: str, anomes: str, gcs_originais: list[str], rota: str | None,
              filtro_extra: str | None = None, col_rota: str = CM.ROTA) -> dict:
    """{rota: {prod: medida}} agregado no servidor por rota x agrupador; se falhar inteira, repete por gerência."""
    obj = M.OBJ_META
    sel = _colunas(cons, obj, [col_rota, CM.AGRUPADOR, medida])
    filtro = e(eq(CM.ANOMES, anomes), ou(CM.AGRUPADOR, M.AGRUPADORES_CONSULTA), filtro_extra,
               eq(col_rota, rota) if rota else None)
    try:
        linhas = cons.linhas(obj, sel, filtro)
    except Exception as erro:   # noqa: BLE001
        if rota or not gcs_originais:
            raise
        log.warning("%s: consulta inteira falhou (%s); repetindo por gerência.", medida, erro)
        linhas = [l for ls in cons.em_paralelo(_por_gerencia(obj, sel, filtro, gcs_originais, rota)).values()
                  for l in ls]
    out: dict = defaultdict(dict)
    for l in linhas:
        r, k = _rota(l.get(col_rota)), M.produto_do_agrupador(l.get(CM.AGRUPADOR))
        if r and k and l.get(medida) not in (None, ""):
            _somar(out[r], k, numero(l.get(medida)))
    return dict(out)


ROTA_META, ROTA_CLIENTE = "rota_meta", "rota_cliente"


def carregar_curva_neg(cons: Consulta, anomes: str, gcs_originais: list[str], rota: str | None, hoje: date,
                       com_restante: bool) -> tuple[dict, dict | None, str]:
    """META_NEG do mês e restante por rota, preferindo a rota da META (como o SAC)."""
    def pela(col: str):
        if not com_restante:
            return _por_rota(cons, CM.META_NEG, anomes, gcs_originais, rota, col_rota=col), None
        return (_por_rota(cons, CM.META_NEG, anomes, gcs_originais, rota, col_rota=col),
                _por_rota(cons, CM.META_NEG, anomes, gcs_originais, rota, filtro_restante(cons, hoje), col))

    try:
        mes, rest = pela(CM.META_ROTA)
        if any(v for ks in mes.values() for v in ks.values()):
            return mes, rest, ROTA_META
        log.warning("META_NEG por %s veio vazia: usando a rota do cliente.", CM.META_ROTA)
    except Exception as erro:   # noqa: BLE001
        log.warning("META_NEG por %s falhou (%s): usando a rota do cliente.", CM.META_ROTA, erro)
    mes, rest = pela(CM.ROTA)
    return mes, rest, ROTA_CLIENTE


def carregar_meta_dia(cons: Consulta, anomes: str, gcs_originais: list[str], rota: str | None, hoje: date) -> dict | None:
    """META_RECUPERAVEL_ROTA de hoje por rota da meta; None se a medida não existir ou falhar."""
    if CM.META_RECUPERAVEL not in set(cons.colunas(M.OBJ_META)):
        log.error("%s não existe no $metadata: meta do dia fica null.", CM.META_RECUPERAVEL)
        return None
    filtro = filtro_hoje(cons, hoje)
    for col in (CM.META_ROTA, CM.ROTA):
        try:
            dia = _por_rota(cons, CM.META_RECUPERAVEL, anomes, gcs_originais, rota, filtro, col_rota=col)
            if dia or col == CM.ROTA:
                return dia
        except Exception as erro:   # noqa: BLE001
            log.warning("%s por %s falhou (%s).", CM.META_RECUPERAVEL, col, erro)
    return None


def carregar_metas_volume(cons: Consulta, anomes: str, rota: str | None) -> dict:
    """META_VOLUME {rota: {prod: meta}}: o maior valor por rota x agrupador (linhas repetem), somado no produto."""
    obj = M.OBJ_META
    sel = _colunas(cons, obj, [CM.META_ROTA, CM.META_AGRUPADOR, CM.META_VOLUME])
    linhas = cons.linhas(obj, sel, e(eq(CM.META_ANOMES, anomes), ou(CM.META_AGRUPADOR, M.AGRUPADORES_CONSULTA),
                                     eq(CM.META_ROTA, rota) if rota else None))
    por_ag: dict = defaultdict(dict)
    for l in linhas:
        r, ag = _rota(l.get(CM.META_ROTA)), normalizar(l.get(CM.META_AGRUPADOR))
        if r and M.produto_do_agrupador(ag) and l.get(CM.META_VOLUME) not in (None, ""):
            por_ag[r][ag] = max(por_ag[r].get(ag, 0.0), numero(l.get(CM.META_VOLUME)))
    metas: dict = defaultdict(dict)
    for r, ags in por_ag.items():
        for ag, v in ags.items():
            _somar(metas[r], M.produto_do_agrupador(ag), v)
    log.info("META_VOLUME em %d rotas", len(metas))
    return dict(metas)


def carregar_agrupadores_meta(cons: Consulta, anomes: str) -> list[dict] | None:
    """Todos os agrupadores com META_VOLUME no mês, [{"nome", "meta"}]: sugestões do painel para os agrupadores extras
    (grafia exata do Datasphere). Mesma conta da meta da rota: o maior valor por rota, somado. None se falhar."""
    try:
        sel = _colunas(cons, M.OBJ_META, [CM.META_AGRUPADOR, CM.META_ROTA, CM.META_VOLUME])
        por_ag: dict = defaultdict(dict)
        for l in cons.linhas(M.OBJ_META, sel, eq(CM.META_ANOMES, anomes)):
            ag, r = limpar(l.get(CM.META_AGRUPADOR)), _rota(l.get(CM.META_ROTA))
            if ag and r and l.get(CM.META_VOLUME) not in (None, ""):
                por_ag[ag][r] = max(por_ag[ag].get(r, 0.0), numero(l.get(CM.META_VOLUME)))
    except Exception as erro:   # noqa: BLE001 - só a lista de sugestões fica sem atualizar
        log.warning("Agrupadores com META_VOLUME indisponíveis (%s): mantida a lista anterior.", erro)
        return None
    return [{"nome": ag, "meta": modelo.r1(sum(v.values()))} for ag, v in sorted(por_ag.items()) if sum(v.values()) > 0]


# ------------------------------------------------------------------ fechamento do mês
def decidir_fechamento(cons: Consulta, hoje: date, linhas_cal: list[dict], gc_da_rota: dict[str, str]) -> Calendario | None:
    """Mês anterior fechado até o fim do 1º dia útil e enquanto alguma gerência não tiver META_VOLUME do mês."""
    dia_util = calmod.dia_util_hoje(linhas_cal, hoje)
    if dia_util <= 1:
        metas_ok, motivo = False, f"dia útil {dia_util}"
    else:
        metas = carregar_metas_volume(cons, hoje.strftime("%Y%m"), None)
        por_gc: dict = defaultdict(float)
        for r, ks in metas.items():
            if r in gc_da_rota:
                por_gc[M.gc_origem(gc_da_rota[r])] += sum(ks.values())
        exigidas = sorted({M.gc_origem(g) for g in gc_da_rota.values()})
        faltam = [g for g in exigidas if por_gc.get(g, 0.0) <= 0]
        metas_ok, motivo = not faltam, f"gerências sem META_VOLUME de {hoje:%m/%Y}: {', '.join(faltam)}"
    if not calmod.em_fechamento(dia_util, metas_ok):
        return None
    ref = calmod.mes_anterior(hoje)
    cal = calmod.com_data_ontem(calmod.fechado(hoje, ref, calmod.total_dias_uteis(linhas_cal, ref)), linhas_cal)
    log.warning("Fechamento do mês: API em %s (%s).", cal.mes_label, motivo)
    return cal


# ------------------------------------------------------------------ tudo junto
def carregar(cons: Consulta, agora: datetime, rota: str | None = None, ref: date | None = None) -> Dados:
    """Dados da rodada. Com `ref` (1º dia de um mês já encerrado), consulta aquele mês como fechado — mesmas
    consultas, só com outro ANOMES_REF —, para regravar o snapshot de um mês em prévia (gerador/fechado.py).
    O cadastro de clientes (gerência, supervisão e vendedor da rota) é sempre o de hoje, como já era no fechamento."""
    hoje = agora.date()
    cal, linhas_cal = carregar_calendario(cons, hoje)
    clientes, gcs = carregar_clientes(cons, rota)
    gc_da_rota = {c.rota: c.gc for c in clientes}
    if ref is not None:
        cal = calmod.com_data_ontem(calmod.fechado(hoje, ref, calmod.total_dias_uteis(linhas_cal, ref)), linhas_cal)
    elif not rota:
        cal = decidir_fechamento(cons, hoje, linhas_cal, gc_da_rota) or cal
    anomes, fech = cal.anomes, cal.fechamento
    pela_meta = M.real_pela_meta(anomes)

    with ThreadPoolExecutor(max_workers=6) as ex:
        f_real = ex.submit(carregar_volume_real, cons, anomes, gcs, rota)
        # pela chave da meta, os pedidos de hoje saem numa consulta própria; a META_NEG do cliente fica como está
        f_cli = ex.submit(carregar_clientes_meta_online, cons, anomes, gcs, rota, not fech and not pela_meta)
        f_on = ex.submit(carregar_online_pela_meta, cons, anomes, gcs, rota) if pela_meta and not fech else None
        f_metas = ex.submit(carregar_metas_volume, cons, anomes, rota)
        f_neg = ex.submit(carregar_curva_neg, cons, anomes, gcs, rota, hoje, not fech)
        f_dia = None if fech else ex.submit(carregar_meta_dia, cons, anomes, gcs, rota, hoje)
        f_ags = None if rota else ex.submit(carregar_agrupadores_meta, cons, anomes)
        f_cob_meta = ex.submit(carregar_cobertura_meta, cons, anomes, rota)
        f_cob = ex.submit(carregar_cobertura_real, cons, anomes, gcs, rota)
        real, real_cli, ev, excl, sem_real = f_real.result()
        meta_cli, online, online_cli = f_cli.result()
        cob_hoje = None
        if f_on:
            online, online_cli, cob_hoje = f_on.result()
        metas = f_metas.result()
        neg_mes, neg_rest, fonte_neg = f_neg.result()
        meta_dia = f_dia.result() if f_dia else None
        agrupadores_meta = f_ags.result() if f_ags else None
        cob_meta, cob = f_cob_meta.result(), f_cob.result()
    # a exclusão derruba a cobertura só de quem ficou sem nenhum volume daquele produto no mês
    cob = _cobertura_sem_excluidos(cob, sem_real)

    rotas = sorted(gc_da_rota)
    dias_restantes = cal.total_dias_uteis - cal.dia_ontem
    volume: dict = defaultdict(dict)
    casos: dict = defaultdict(list)
    for r in rotas:
        for k in M.IDS_PRODUTOS:
            nm, rl = neg_mes.get(r, {}).get(k), real.get(r, {}).get(k)
            meta, rest, caso = modelo.meta_e_restante(metas.get(r, {}).get(k), nm, (neg_rest or {}).get(r, {}).get(k),
                                                      dias_restantes, cal.total_dias_uteis,
                                                      direto=fonte_neg == ROTA_META)
            if caso == modelo.SEM_META_ROTA and k in M.SO_META_VOLUME:
                meta, rest, caso = 0.0, 0.0, None   # como o SAC: sem META_VOLUME, meta 0
            if meta is None and rl is None:
                continue
            if caso in (modelo.SEM_CURVA, modelo.SEM_META_ROTA):
                casos[caso].append(f"{r}/{M.NOME_PRODUTO[k]}")
            volume[r][k] = VolumeRota(meta=meta, real=rl or 0.0, neg_restante=None if fech else rest,
                                      meta_dia=None if meta_dia is None else meta_dia.get(r, {}).get(k, 0.0))
    # clientes em rotas EV*: uma rota oculta por gerência com o Real deles (meta 0: só soma no total)
    eventuais = {}
    gcs_com_rota = set(gc_da_rota.values())
    for gc, ks in sorted(ev.items()):
        if gc not in gcs_com_rota:
            continue
        r = M.rota_eventuais(gc)
        eventuais[r] = gc
        for k, v in ks.items():
            volume[r][k] = VolumeRota(meta=0.0, real=v, neg_restante=None if fech else 0.0,
                                      meta_dia=None if meta_dia is None else 0.0)

    avisos = []
    if fonte_neg == ROTA_CLIENTE:
        avisos.append("META_NEG pela rota da meta indisponível: tendência pela curva da rota do cliente")
    if casos[modelo.SEM_CURVA]:
        avisos.append("Tendência por dias úteis (META_VOLUME sem curva de META_NEG) em: " + ", ".join(casos[modelo.SEM_CURVA]))
    if casos[modelo.SEM_META_ROTA]:
        avisos.append("Meta = soma de META_NEG (sem META_VOLUME) em: " + ", ".join(casos[modelo.SEM_META_ROTA]))
    if cob_meta is None or cob is None:
        avisos.append("Cobertura indisponível: colunas de cobertura ausentes no modelo")
    if pela_meta:
        fora = {r: sum(ks.values()) for r, ks in real.items() if r not in gc_da_rota and not M.rota_eventual(r)}
        if fora:
            avisos.append("Real pela rota da meta em rotas fora da base de clientes (fica fora da API): "
                          + ", ".join(f"{r} {v:,.1f}" for r, v in sorted(fora.items())))

    # clientes: META_NEG do cliente x Vol Real do cliente (só rotas da base)
    vol_cli: dict = {}
    for r in rotas:
        pvs = set(meta_cli.get(r, {})) | set(real_cli.get(r, {}))
        if pvs:
            vol_cli[r] = {pv: {k: (meta_cli.get(r, {}).get(pv, {}).get(k), real_cli.get(r, {}).get(pv, {}).get(k, 0.0))
                               for k in M.IDS_PRODUTOS
                               if k in meta_cli.get(r, {}).get(pv, {}) or k in real_cli.get(r, {}).get(pv, {})}
                          for pv in pvs}
    return Dados(agora=agora, cal=cal, clientes=clientes, volume=dict(volume), volume_cliente=vol_cli,
                 exclusoes=excl,
                 online=None if online is None else {r: v for r, v in online.items() if r in gc_da_rota},
                 online_cliente={r: v for r, v in online_cli.items() if r in gc_da_rota},
                 eventuais=eventuais, avisos=avisos, agrupadores_meta=agrupadores_meta, gcs_originais=gcs,
                 **_cobertura(cob_meta, cob, cob_hoje, set(gc_da_rota), fech))


def _cobertura_sem_excluidos(cob: dict | None, sem_real: set) -> dict | None:
    """Tira da cobertura os (rota, pv, produto) que ficaram sem nenhum volume por causa de uma exclusão.

    Quem tem outra nota do mesmo produto no mês continua coberto: só sai quem perdeu todo o volume.
    Função pura; `cob` é {rota: {pv: {produtos}}} de carregar_cobertura_real.
    """
    if not sem_real or cob is None:
        return cob
    novo = {}
    for r, pvs in cob.items():
        novo[r] = {pv: {k for k in ks if (r, pv, k) not in sem_real} for pv, ks in pvs.items()}
        novo[r] = {pv: ks for pv, ks in novo[r].items() if ks}
    return novo


def _cobertura(meta: dict | None, cob: dict | None, hoje: dict | None, rotas: set[str], fechamento: bool) -> dict:
    """Campos de cobertura de tipos.Dados, só com as rotas da base (como o volume)."""
    if meta is None or cob is None:
        return {}
    return {"cobertura_meta": {r: v for r, v in meta.items() if r in rotas},
            "cobertura_cliente": {r: v for r, v in cob.items() if r in rotas},
            "cobertura_hoje_cliente": None if fechamento or hoje is None
            else {r: v for r, v in hoje.items() if r in rotas}}


# ------------------------------------------------------------------ Missões Guiadas
# O Datasphere recusa (HTTP 400) a consulta que passa de 1.000.000 de registros (MaxResultRecords, contado em células:
# linhas x colunas). Em 22/12/2026 os 92 produtos da base de dezembro passaram do limite numa chamada só (1.000.144; em
# 24/12, 1.051.820) e as Missões pararam de atualizar. Em lotes de 20 produtos são 5 chamadas, cada uma bem abaixo.
PRODUTOS_POR_LOTE = 20


def carregar_cobertura_missoes(cons: Consulta, anomes: str, produtos: list[str],
                               rota: str | None = None) -> dict[tuple[int, str], tuple[str, bool]] | None:
    """Cobertura por cliente x CÓDIGO DE PRODUTO no mês, para o cruzamento das Missões Guiadas.

    {(cliente, código do produto): (rota da META, coberto só hoje?)}. Uma linha por par (medido em 18/11/2026:
    sem o agrupador no groupby, cada par sai exatamente uma vez e numa rota da meta só), e os dois lados são
    disjuntos no próprio modelo — FX_COBERTURA_WF_ONLINE só marca quem ainda não estava coberto no mês. É a
    regra P4 ("um par conta uma vez só") vinda pronta da fonte, não imposta aqui.

    `produtos`: os códigos da base de elegíveis do mês — a consulta é restrita a eles (43 códigos e ~26,7 mil
    linhas em nov/26). Só as colunas necessárias no $select: o modelo tem dado pessoal.
    A consulta sai em lotes de PRODUTOS_POR_LOTE, em paralelo. O lote não muda a conta: cada par tem um produto só,
    logo cai em um lote só. Um lote que falhe derruba a consulta inteira (nunca meio número).
    None quando a coluna do código do produto não existe no modelo (a API segue sem as missões).
    """
    produtos = list(dict.fromkeys(produtos))
    if not produtos:
        return {}
    if faltam := _sem_colunas(cons, [CM.PRODUTO, CM.COB_REAL]):
        log.warning("%s não existe no $metadata: Missões Guiadas pelo cruzamento indisponíveis.", ", ".join(faltam))
        return None
    sel = _colunas(cons, M.OBJ_META, [CM.META_ROTA, CM.CLIENTE, CM.PRODUTO, CM.COB_REAL], [CM.COB_ONLINE])
    partes = {}
    for i in range(0, len(produtos), PRODUTOS_POR_LOTE):
        filtro = e(eq(CM.META_ANOMES, anomes), ou(CM.PRODUTO, produtos[i:i + PRODUTOS_POR_LOTE]),
                   M.FILTRO_PEDIDOS_ONLINE, eq(CM.META_ROTA, rota) if rota else None)
        partes[f"lote {i // PRODUTOS_POR_LOTE + 1}"] = (M.OBJ_META, sel, filtro)
    cob: dict[tuple[int, str], tuple[str, bool]] = {}
    for l in (l for ls in cons.em_paralelo(partes).values() for l in ls):
        r, pv, prod = _rota(l.get(CM.META_ROTA)), inteiro(l.get(CM.CLIENTE)), limpar(l.get(CM.PRODUTO))
        if not r or pv is None or not prod:
            continue
        if numero(l.get(CM.COB_REAL)) > 0:
            cob[(pv, prod)] = (r, False)
        elif CM.COB_ONLINE in sel and numero(l.get(CM.COB_ONLINE)) > 0:
            cob.setdefault((pv, prod), (r, True))   # o realizado tem precedência: nunca conta duas vezes
    log.info("Cobertura das missões: %d pares (cliente x produto) em %d produtos (%d lote(s))",
             len(cob), len(produtos), len(partes))
    return cob


def carregar_cobertura_origem(cons: Consulta, anomes: str, origens: list[str], clientes: set[int],
                              rota: str | None = None) -> dict[tuple[int, str], tuple[str, bool]] | None:
    """Positivação do cliente no mês por ORIGEM DO PEDIDO, para a missão que é medida pela origem (a Digital).

    {(cliente, valor da origem): (rota da META, coberto só hoje?)} — a MESMA forma de
    carregar_cobertura_missoes, com o valor da origem no lugar do código do produto, para o cruzamento de
    gerador/missoes.py ser um só.

    A medida é a cobertura (`FX_COBERTURA_REALIZADO` até ontem, `FX_COBERTURA_WF_ONLINE` hoje) com a origem no
    $filter: o cliente conta quando tem QUALQUER positivação do mês com aquela origem, e conta uma vez só —
    os dois lados são disjuntos no próprio modelo, como na cobertura por produto. Sem o produto no groupby o
    modelo devolve uma linha por cliente (medido em 08/12/2026: 5.926 linhas e 5.926 clientes distintos em
    'B2B'), então a rota da meta de um cliente é uma só; se deixar de ser, a rodada avisa.

    `origens`: os valores da base de elegíveis do mês (`Base.valores_origem`) — a consulta é restrita a eles,
    como a de produto é restrita aos códigos da base. `clientes`: os elegíveis da missão, usados para recortar
    o resultado AQUI, fora da consulta: 936 códigos no $filter dariam oito chamadas de ~3s em cada rodada de
    15 min (medido em 08/12/2026) contra uma só, e a consulta por produto já faz esse recorte do mesmo jeito.
    No $select só as quatro colunas necessárias: o modelo tem dado pessoal e nada daqui é publicado.

    None quando a coluna da origem não existe no modelo: quem chama não publica número nenhum (o pilar fica
    "sem dados"), porque uma missão medida pela origem não tem como sair pela cobertura de produto.
    """
    if not origens or not clientes:
        return {}
    if faltam := _sem_colunas(cons, [CM.ORIGEM, CM.COB_REAL]):
        log.warning("%s não existe no $metadata: missão por origem do pedido indisponível.", ", ".join(faltam))
        return None
    sel = _colunas(cons, M.OBJ_META, [CM.META_ROTA, CM.CLIENTE, CM.ORIGEM, CM.COB_REAL], [CM.COB_ONLINE])
    filtro = e(eq(CM.META_ANOMES, anomes), ou(CM.ORIGEM, origens), M.FILTRO_PEDIDOS_ONLINE,
               eq(CM.META_ROTA, rota) if rota else None)
    cob: dict[tuple[int, str], tuple[str, bool]] = {}
    repetidos = 0
    for l in cons.linhas(M.OBJ_META, sel, filtro):
        r, pv, org = _rota(l.get(CM.META_ROTA)), inteiro(l.get(CM.CLIENTE)), limpar(l.get(CM.ORIGEM))
        if not r or pv is None or not org or pv not in clientes:
            continue
        if numero(l.get(CM.COB_REAL)) > 0:
            if (pv, org) in cob and cob[(pv, org)][0] != r:
                repetidos += 1      # cliente coberto em duas rotas da meta: a atribuição seria arbitrária
            cob[(pv, org)] = (r, False)
        elif CM.COB_ONLINE in sel and numero(l.get(CM.COB_ONLINE)) > 0:
            cob.setdefault((pv, org), (r, True))   # o realizado tem precedência: nunca conta duas vezes
    if repetidos:
        log.warning("Aviso: %d par(es) (cliente x origem) apareceram em mais de uma rota da meta; "
                    "a realização ficou na última lida", repetidos)
    log.info("Cobertura por origem do pedido: %d par(es) (cliente x origem) em %d valor(es) de origem",
             len(cob), len(origens))
    return cob


def carregar_missoes(cons: Consulta, rota: str | None = None) -> list[dict] | None:
    """Realizado de cada missão (AM_FAT_BND_GM_PROGRESSO_TAREFA), no total e por rota; sem filtro de data.

    Uma consulta só, com missão x rota no groupby (o modelo soma tarefas e clientes). Devolve
    [{"codigo", "nome", "realizado", "rotas": {rota: realizado}}] em ordem de código, ou None quando o modelo ou uma
    coluna não existe (a API segue sem as missões). Linhas sem rota contam só no total da missão.
    """
    C = M.ColMissao
    try:
        sel = _colunas(cons, M.OBJ_MISSOES, [C.CODIGO, C.NOME, C.ROTA, C.REALIZADO])
    except Exception as erro:   # noqa: BLE001 - modelo fora do ar ou sem a coluna: segue sem as missões
        log.warning("Missões Guiadas indisponíveis: %s", erro)
        return None
    missoes: dict[str, dict] = {}
    for l in cons.linhas(M.OBJ_MISSOES, sel, eq(C.ROTA, rota) if rota else None):
        codigo = limpar(l.get(C.CODIGO))
        if not codigo:
            continue
        m = missoes.setdefault(codigo, {"codigo": codigo, "nome": limpar(l.get(C.NOME)), "realizado": 0.0, "rotas": {}})
        valor = numero(l.get(C.REALIZADO))
        m["realizado"] += valor
        r = _rota(l.get(C.ROTA))
        if not _vazio(r):
            _somar(m["rotas"], r, valor)
    log.info("Missões Guiadas: %d missões", len(missoes))
    return [missoes[c] for c in sorted(missoes, key=lambda c: (len(c), c))]


# ------------------------------------------------------------------ rodada incremental (gerador/base_dia.py)
def assinatura_real(cons: Consulta, anomes: str) -> dict[str, float]:
    """Vol Real do mês por agrupador e a cobertura por agrupador e status ("cob|<agrupador>"), numa consulta só e sem
    rota nem cliente no groupby. Barata, serve só para saber se o Real (até ontem) mudou desde a base do dia: a soma da
    cobertura entre status não é a cobertura do agrupador, mas muda quando ela muda."""
    col_mes, col_ag, _ = _chaves(anomes)
    sel = _colunas(cons, M.OBJ_META, [col_ag, CM.NF_STATUS, CM.VOL_MES], [CM.COB_REAL])
    filtro = e(eq(col_mes, anomes), ou(col_ag, M.AGRUPADORES_CONSULTA), M.FILTRO_PEDIDOS_ONLINE)
    out: dict[str, float] = {}
    for l in cons.linhas(M.OBJ_META, sel, filtro):
        ag = normalizar(l.get(col_ag))
        if M.status_nf_real(l.get(CM.NF_STATUS)):
            _somar(out, ag, numero(l.get(CM.VOL_MES)))
        if CM.COB_REAL in sel:
            _somar(out, f"cob|{ag}", numero(l.get(CM.COB_REAL)))
    return {ag: round(v, 3) for ag, v in sorted(out.items())}


def atualizar_online(cons: Consulta, agora: datetime, base: Dados) -> Dados:
    """A base do dia (tudo menos o Online) com os pedidos de hoje consultados agora: só as consultas do Online.
    Vale só para mês aberto pela chave da meta (base_dia.utilizavel confere antes)."""
    online, online_cli, cob_hoje = carregar_online_pela_meta(cons, base.cal.anomes, list(base.gcs_originais), None)
    rotas = {c.rota for c in base.clientes}
    return replace(base, agora=agora, avisos=list(base.avisos),
                   online={r: v for r, v in online.items() if r in rotas},
                   online_cliente={r: v for r, v in online_cli.items() if r in rotas},
                   cobertura_hoje_cliente=None if base.cobertura_meta is None or cob_hoje is None
                   else {r: v for r, v in cob_hoje.items() if r in rotas})
