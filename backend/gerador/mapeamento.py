"""
mapeamento.py — TODAS as tabelas fixas e nomes de colunas usados pelo gerador.

É o único arquivo a ajustar quando o modelo do Datasphere mudar ou quando entrar/sair um produto.
Colunas, filtros e regras especiais de rota foram copiados do projeto "Desempenho de Rotas"
(backend/gerador/mapeamento.py, conferido pela TI em 13/10/2026 e 20/10/2026).
"""
from __future__ import annotations

import re

from .texto import normalizar

# ---------------------------------------------------------------------------
# Objetos (views) do space DW_BND_COM_SAP
# ---------------------------------------------------------------------------
OBJ_META = "AM_FAT_BND_ANALISE_META"          # "Análise Metas v2" (vem de DATASPHERE_ASSET)
OBJ_BASE_CLIENTE = "AM_BND_BASE_CLIENTE"      # "Base Clientes": rota, GC/SV/vendedor
OBJ_CALENDARIO = "AM_BND_MTR_CALENDARIO_DATA_ATUAL"  # dias úteis do mês
OBJ_MISSOES = "AM_FAT_BND_GM_PROGRESSO_TAREFA"  # "Análise Progresso Tarefa": Missões Guiadas (missão x tarefa x cliente)


# ---------------------------------------------------------------------------
# PRODUTOS DA API
# ---------------------------------------------------------------------------
# id (usado nos JSONs e nos endereços), nome exibido e os agrupadores do Datasphere (coluna
# DS_AGRUPADOR_Agrupador_Prod / AGRUPADOR_PRODU_Chave_Meta_SAP) que somam no produto.
# ATENÇÃO: escreva o agrupador EXATAMENTE como vem do Datasphere (maiúsculas e acentos): ele vai no $filter
# da consulta, que é exato. Depois, na leitura das linhas, a comparação é sem acento/caixa e pelo nome inteiro.
#
# Grafia conferida no Datasphere em 22/10/2026 (scripts/descobrir_produtos.py): são os agrupadores que têm
# META_VOLUME de rota. "Sabores Tt" e "Refrigerantes Retornavel" são os nomes reais de Sabores e Retornáveis.
# Se um produto for a soma de mais de um agrupador, liste todos (ex.: ["Retornavel 1l", "Retornavel 2l"]).
# "Refrigerantes Individual" (pilar Refri Single e gatilho de Refrigerantes do painel Desafio Q4): mesma grafia
# da base do SAC usada pelo painel.
# "meta_so_meta_volume": a meta da rota é só a META_VOLUME, como no SAC: rota sem META_VOLUME fica com meta 0, sem
# cair na soma da META_NEG. Refrigerantes Individual não tem META_VOLUME em algumas rotas (A11-A37 em out/26) e o
# SAC mostra meta 0 nelas (conferido com a base do painel em 26/10/2026).
PRODUTOS_FIXOS: list[dict] = [
    {"id": "sucos", "nome": "Vol. Sucos", "agrupadores": ["Sucos"]},
    {"id": "powerade", "nome": "Vol. Powerade", "agrupadores": ["Powerade"]},
    {"id": "sabores", "nome": "Vol. Sabores", "agrupadores": ["Sabores Tt"]},
    {"id": "retornaveis", "nome": "Vol. Retornáveis", "agrupadores": ["Refrigerantes Retornavel"]},
    {"id": "individuais", "nome": "Vol. Individuais", "agrupadores": ["Refrigerantes Individual"],
     "meta_so_meta_volume": True},
    # Categoria Refrigerantes do SAC (gatilho de 95% do painel Desafio Q4): o agrupador "Refrigerantes" tem todos os
    # itens de refri, então contém Individuais, Retornáveis e parte de Sabores (não some com eles).
    {"id": "refrigerantes", "nome": "Vol. Refrigerantes", "agrupadores": ["Refrigerantes"],
     "meta_so_meta_volume": True},
]
# Fixos + agrupadores extras incluídos pelo admin do painel (incluir_agrupadores); o resto do gerador lê estes nomes.
PRODUTOS: list[dict] = []
IDS_PRODUTOS: list[str] = []
SO_META_VOLUME: set[str] = set()
NOME_PRODUTO: dict[str, str] = {}
AGRUPADORES_CONSULTA: list[str] = []
_INDICE_PRODUTO: dict[str, str] = {}

EXTRAS_MAX = 10
_ID_EXTRA = re.compile(r"^[a-z0-9_]{1,30}$")


def _texto_valido(valor: object, tamanho: int) -> bool:
    return isinstance(valor, str) and 0 < len(valor.strip()) <= tamanho and valor.isprintable()


def incluir_agrupadores(extras: list[dict]) -> list[str]:
    """Produtos = fixos + agrupadores extras do painel (frontend/ajustes.json -> "agrupadores").

    Cada extra: {"id", "nome", "agrupador"}, com o agrupador escrito como no Datasphere (vai no $filter, que é exato).
    Meta só pela META_VOLUME, como o SAC. Os inválidos, repetidos ou que colidem com os fixos ficam de fora, com aviso.
    Chamar de novo troca os extras (incluir_agrupadores([]) volta só aos fixos). Devolve os avisos.
    """
    global PRODUTOS, IDS_PRODUTOS, SO_META_VOLUME, NOME_PRODUTO, AGRUPADORES_CONSULTA, _INDICE_PRODUTO
    produtos, avisos = [dict(p) for p in PRODUTOS_FIXOS], []
    ids = {p["id"] for p in produtos}
    agrupadores = {normalizar(a) for p in produtos for a in p["agrupadores"]}
    for x in extras or []:
        x = x if isinstance(x, dict) else {}
        rotulo = x.get("agrupador") or x.get("id") or "?"
        if not (_ID_EXTRA.match(str(x.get("id", ""))) and _texto_valido(x.get("nome"), 40)
                and _texto_valido(x.get("agrupador"), 80)):
            avisos.append(f"agrupador extra ignorado (id, nome ou agrupador inválido): {rotulo}")
        elif x["id"] in ids or normalizar(x["agrupador"]) in agrupadores:
            avisos.append(f"agrupador extra ignorado (já existe na API): {rotulo}")
        elif len(produtos) - len(PRODUTOS_FIXOS) >= EXTRAS_MAX:
            avisos.append(f"agrupador extra ignorado (máximo de {EXTRAS_MAX} extras): {rotulo}")
        else:
            produtos.append({"id": x["id"], "nome": f"Vol. {x['nome'].strip()}", "agrupadores": [x["agrupador"].strip()],
                             "meta_so_meta_volume": True, "extra": True})
            ids.add(x["id"])
            agrupadores.add(normalizar(x["agrupador"]))
    PRODUTOS = produtos
    IDS_PRODUTOS = [p["id"] for p in PRODUTOS]
    SO_META_VOLUME = {p["id"] for p in PRODUTOS if p.get("meta_so_meta_volume")}
    NOME_PRODUTO = {p["id"]: p["nome"] for p in PRODUTOS}
    AGRUPADORES_CONSULTA = sorted({a for p in PRODUTOS for a in p["agrupadores"]})
    _INDICE_PRODUTO = {normalizar(a): p["id"] for p in PRODUTOS for a in p["agrupadores"]}
    return avisos


incluir_agrupadores([])


def produto_do_agrupador(agrupador: object) -> str | None:
    """'SUCOS' / 'Sucos' -> 'sucos'; agrupador fora da API -> None."""
    return _INDICE_PRODUTO.get(normalizar(agrupador))


class ColMeta:
    """Colunas do AM_FAT_BND_ANALISE_META (mesmos nomes do projeto da TI)."""
    ANOMES = "ANOMES_REF"
    ROTA = "CD_ROTA_Clien"                           # rota atual do cliente
    GC = "DS_GC_AGRUPADA_ATUAL_Clien"
    GC_COMERCIAL = "DS_GERENCIA_COMERCIAL_AT_Clien"  # gerência comercial do cliente (Real de rotas EV*)
    CLIENTE = "CD_CLIENTE"
    AGRUPADOR = "DS_AGRUPADOR_Agrupador_Prod"
    # Código do produto ("Cód. Produto" nas stories do SAC). Entra no groupby SÓ na consulta das Missões
    # Guiadas (gerador/missoes.py), que precisa da cobertura por cliente x PRODUTO, não por agrupador.
    # Conferido no $metadata em 18/11/2026: o modelo tem 274 colunas e esta é a do código (Edm.String, '1002').
    # Atenção: um mesmo produto aparece em mais de um agrupador da meta (216 de 242 em nov/26), então o
    # agrupador NÃO pode entrar na chave dessa consulta — ele multiplicaria o par (cliente, produto).
    PRODUTO = "CD_PRODUTO_Produto"
    # Origem do pedido (rótulo "Origem" no modelo, Edm.String). Entra SÓ na consulta da missão medida pela
    # ORIGEM das Missões Guiadas (gerador/missoes.py), que não é apurada por cobertura de produto.
    # Valores do mês, medidos em 08/12/2026 em dezembro pela chave da meta: 'Coke ToGo' (11.778 linhas),
    # 'B2B' (5.926), 'Infocom' (2.577), 'Cokenet' (213), 'Attende' (15), 'EDI' (11) e 'Pedido Basis' (3).
    # O valor do app Band ToGo é 'B2B' (confirmado pela Karen em 08/12/2026) e NUNCA se deduz pelo nome:
    # 'Coke ToGo' era o outro candidato e daria 432 realizações em 172 rotas. Só o 'B2B' reconcilia com a
    # planilha do Back Office do corte de 08/12 — 321 realizações em 154 rotas, os dois números exatos.
    # Não confundir com FL_DIGITALIZADO_B2B_Clien (atributo do cliente), META_B2B (medida de meta) nem
    # FONTE (o sistema de origem do registro).
    ORIGEM = "ORIGEM_Pedido"
    DATA = "DATA_MOVIMENTO"
    FONTE = "FONTE"                                  # 'Basis', 'WF Online', 'Meta NEG'
    SITUACAO_PEDIDO = "SITUACAO_Pedido"              # 'Inc. e Exp.', 'Cancelado', 'Reprovado', 'Meta NEG'
    VOL_MES = "FX_VOL_PADRAO_FAT"                    # volume padrão faturado no mês
    VOL_ONLINE = "FX_VOL_PADRAO_WF_ONLINE"           # volume padrão dos pedidos de hoje
    NF_STATUS = "NF_STATUS_Nota_Fiscal"              # Vol Real só com os status de STATUS_NF_REAL
    # Número da nota fiscal. Entra no groupby do Vol Real SÓ nos meses com exclusão declarada
    # (gerador/exclusoes.py): é a única chave que identifica uma nota sozinha. A chave mês + cliente + rota +
    # data + agrupador não serve — em 13/11/2026 a R32/Powerade/31-10 tinha quatro notas iguais do mesmo cliente.
    NF = "NF_NRONF_Nota_Fiscal"
    # lado "Chave_Meta_SAP" do modelo
    META_ANOMES = "ANOMES_REF_Chave_Meta_SAP"
    META_ROTA = "CD_ROTA_Chave_Meta_SAP"
    META_AGRUPADOR = "AGRUPADOR_PRODU_Chave_Meta_SAP"
    META_VOLUME = "META_VOLUME_Chave_Meta_SAP"       # meta de volume da rota no mês (denominador, como o SAC)
    META_NEG = "META_NEG"                            # meta distribuída por cliente e por dia (curva e meta do cliente)
    META_RECUPERAVEL = "META_RECUPERAVEL_ROTA"       # meta do dia (DATA_MOVIMENTO = hoje), pela rota da meta
    # cobertura (clientes que compraram): 0 ou 1 por cliente x agrupador; soma entre clientes e rotas, nunca entre produtos
    META_COBERTURA = "META_COBERTURA_Chave_Meta_SAP"  # meta de cobertura da rota no mês (como a META_VOLUME)
    COB_REAL = "FX_COBERTURA_REALIZADO"               # cliente coberto no mês (faturado, até ontem)
    COB_ONLINE = "FX_COBERTURA_WF_ONLINE"             # pedido de hoje de cliente ainda não coberto no mês


class ColBase:
    """Colunas do AM_BND_BASE_CLIENTE."""
    ROTA = "CD_ROTA"
    CLIENTE = "CD_CLIENTE"
    NOME = "NM_NOME_FANTASIA"
    SEGMENTO = "DS_SEGMENTO"
    GC = "DS_GC_AGRUPADA_ATUAL"
    SUPERVISOR = "DS_SUPERVISOR_ATUAL"
    NOME_SUPERVISOR = "DS_NOME_SUPERVISOR_ATUAL"
    VENDEDOR = "DS_VENDEDOR_ATUAL"
    QUANTIDADE = "QUANTIDADE"   # medida (o modo analítico exige ao menos uma)


class ColMissao:
    """Colunas do AM_FAT_BND_GM_PROGRESSO_TAREFA usadas pela API — SÓ estas vão no $select.

    O modelo também traz CPF/CNPJ, telefone, e-mail, endereço, limite de crédito e saldo do cliente; a API é
    pública, então nenhuma dessas colunas pode entrar aqui. O VL_PCT_PROGRESSO é uma média por registro (não é
    realizado / meta) e não se soma: fica de fora.
    """
    CODIGO = "CD_MISSAO_Misso"
    NOME = "NM_MISSAO_Misso"
    ROTA = "CD_ROTA_Clien"          # rota atual do cliente (a mesma coluna de ColMeta.ROTA)
    REALIZADO = "VL_REALIZADO"      # medida: soma entre tarefas, clientes e rotas


class ColCalendario:
    DATA = "DATA"
    DIAS_UTEIS_MES = "NO_DIAS_UTEIS_MES"
    DIA_UTIL = "NO_DIA_UTIL"
    DIAS_RESTANTES = "NO_DIAS_UTEIS_RESTANTES"


# ---------------------------------------------------------------------------
# Filtros (iguais aos do projeto da TI)
# ---------------------------------------------------------------------------
GC_ORIGEM = ["Gc. G1", "Gc. G2", "Gc. G3", "Gc. Ap", "Gc. It_Mo",
             "Gc. At", "Gc. An", "Gc. Sl", "Gc. Rv", "Gc. Pa_Di", "Gc. Ur_Ri", "Gc. Gu_Po"]
GC_SIGLAS_ORIGEM = {
    "G1": ["G1"], "G2": ["G2"], "G3": ["G3"], "AP": ["AP"], "IT_MO": ["IT", "MO"],
    "AT": ["AT"], "AN": ["AN"], "SL": ["SL"], "RV": ["RV"],
    "PA_DI": ["PA", "DI"], "UR_RI": ["UR", "RI"], "GU_PO": ["GU", "PO"],
}
FILTRO_BASE_CLIENTE = "FL_CORRENTE eq 'S' and STATUS_CLIENTE eq 'Ativo'"
SV_IGNORAR_PREFIXOS = ("SV.BL.",)        # balcão
ROTAS_IGNORAR_PREFIXOS = ("EV",)          # rotas eventuais
# Pedidos de hoje: só 'Inc. e Exp.' (as linhas Basis e Meta NEG passam sem filtro)
FILTRO_PEDIDOS_ONLINE = f"({ColMeta.FONTE} ne 'WF Online' or {ColMeta.SITUACAO_PEDIDO} eq 'Inc. e Exp.')"
# Vol Real (critério do SAC): FX_VOL_PADRAO_FAT só com estes NF_STATUS (comparados por normalizar())
STATUS_NF_REAL = ["Acertado", "Meta Neg", "Em Aberto"]
# Real e Online pela chave da META, como a story do SAC (decisão da Karen em 03/11/2026): mês e agrupador da meta
# (ANOMES_REF_Chave_Meta_SAP, AGRUPADOR_PRODU_Chave_Meta_SAP) e rota da meta (CD_ROTA_Chave_Meta_SAP). Venda sem chave
# de meta (mês 210012, agrupador '--': quase toda de rota eventual EV*) fica fora, e o Real de um agrupador só aparece
# depois que a meta dele é carregada, como no SAC.
# Vale para TODO o trimestre desde 16/11/2026 (decisão informada pela Karen): outubro passou a ser calculado como
# novembro, para o incentivo inteiro sair pelo mesmo critério do SAC e do flash de vendas. Antes do corte vale a chave
# do faturamento (ANOMES_REF, DS_AGRUPADOR_Agrupador_Prod e a rota do cliente); o mecanismo fica de pé para o caso de
# um mês futuro precisar de outro corte. O mês é comparado como texto de 6 dígitos.
REAL_PELA_META_DESDE = "202610"


def real_pela_meta(anomes: str) -> bool:
    """True quando o Real e o Online do mês saem pela chave da meta (como o SAC)."""
    return str(anomes) >= REAL_PELA_META_DESDE

# As 16 gerências na ordem de exibição, com o nome da praça
GC_NOMES = {
    "AN": "Anápolis", "AP": "Aparecida", "AT": "Atacados", "G1": "Goiânia 01", "G2": "Goiânia 02",
    "G3": "Goiânia 03", "PA": "Palmas", "DI": "Dianópolis", "RV": "Rio Verde", "SL": "São Luís",
    "GU": "Gurupi", "PO": "Porangatu", "IT": "Itumbiara", "MO": "Morrinhos", "UR": "Uruaçu", "RI": "Rialma",
}

# Rotas com tratamento especial (listas do projeto da TI). Entram nos totais de supervisão e gerência,
# como no SAC; o campo "tipo" da rota permite ao front escondê-las ou destacá-las.
NEUTRALIZA_ROTAS = ["A41", "431", "251", "I31", "M31", "C31", "R31", "S31", "U31", "151", "O21", "551"]
VIRTUAIS_ROTAS = ["A42", "A43", "A44", "R32"]
TIPO_NORMAL, TIPO_NEUTRALIZA, TIPO_VIRTUAL, TIPO_EVENTUAL = "normal", "neutraliza", "virtual", "eventual"


def tipo_rota(rota: str) -> str:
    if rota in NEUTRALIZA_ROTAS:
        return TIPO_NEUTRALIZA
    if rota in VIRTUAIS_ROTAS:
        return TIPO_VIRTUAL
    return TIPO_NORMAL


def rota_eventual(rota: str) -> bool:
    """Rota eventual da base/vendas ('EV5', 'EVD')."""
    return bool(rota) and rota.upper().startswith(ROTAS_IGNORAR_PREFIXOS)


def rota_eventuais(gc: str) -> str:
    """Rota oculta com o Real dos clientes em rotas EV* da gerência ('AP' -> 'AP-EV')."""
    return f"{gc}-EV"


def sv_eventuais(gc: str) -> str:
    return f"SV.{gc}.EV"


# ---------------------------------------------------------------------------
# GC e supervisor: códigos curtos ('G1', 'SV.G1.1').
# Fonte: 'Gc. G1', 'Sv. G1.1', 'Sv. G3. 1' (com espaço), 'Sv. It. 1'.
# ---------------------------------------------------------------------------
_SV = re.compile(r"^SV\.([A-Z0-9]+)\.(\d+)$")


def codigo_sv(valor: object) -> str:
    """'Sv. G3. 1' -> 'SV.G3.1'."""
    return normalizar(valor).replace(" ", "")


def sv_valido(sv: str) -> bool:
    return bool(_SV.match(sv)) and not sv.startswith(SV_IGNORAR_PREFIXOS)


def gc_do_sv(sv: str) -> str:
    """'SV.IT.1' -> 'IT' (separa IT e MO, que vêm juntas na gerência de origem)."""
    m = _SV.match(sv)
    return m.group(1) if m else ""


def codigo_gc(valor: object) -> str:
    """'Gc. G1' -> 'G1'; 'Gc. It_Mo' -> 'IT_MO'."""
    chave = normalizar(valor).replace(" ", "")
    return chave[3:] if chave.startswith("GC.") else chave


def rota_valida(rota: str) -> bool:
    return bool(rota) and not rota_eventual(rota)


def status_nf_real(valor: object) -> bool:
    return normalizar(valor) in {normalizar(s) for s in STATUS_NF_REAL}


_ORIGEM_DA_SIGLA = {sigla: origem for origem, siglas in GC_SIGLAS_ORIGEM.items() for sigla in siglas}


def gc_origem(gc: str) -> str:
    """'IT'/'MO' -> 'IT_MO', 'PA' -> 'PA_DI', 'G1' -> 'G1'."""
    return _ORIGEM_DA_SIGLA.get(gc, gc)


def sigla_esperada(gc_original: object, sigla: str) -> bool:
    return sigla in GC_SIGLAS_ORIGEM.get(codigo_gc(gc_original), [codigo_gc(gc_original)])
