"""
missoes.py — Missões Guiadas pelo CRUZAMENTO entre a base de elegíveis e a cobertura por cliente x produto.

Decisão informada pela Karen em 17/11/2026 (documento de regras, seção 4). O realizado do pilar deixa de sair do
AM_FAT_BND_GM_PROGRESSO_TAREFA e passa a sair do AM_FAT_BND_ANALISE_META, pela cobertura: a PRIMEIRA compra do
produto pelo cliente no mês marca a missão; compras seguintes não contam de novo. É a mesma conta por outro
caminho — a conferência da IM em 17/11/2026 reproduziu o missoes.json da fonte antiga exatamente (1.127
realizações em 209 rotas, zero divergências) — e, de quebra, o pilar ganha o **Online (hoje)**, que a fonte
antiga não enxerga.

A base de elegíveis
-------------------
Ela é MONTADA À MÃO todo mês (informado pela Karen em 18/11/2026): não existe em modelo nenhum do Datasphere.
Mora em `backend/dados/missoes/AAAAMM.csv`, DENTRO do repositório e FORA de `frontend/` e de `api/v1/` — o
arquivo tem código de cliente e o site é público. Entra por PR comum. **Nada dela é publicado na API**: do
arquivo saem só contagens por rota.

Formato (o menor passo manual possível): CSV UTF-8, separador `;`, cabeçalho e três colunas —
`missao;cod_produto;cod_cliente`. A chave é a concatenação das três; o resto o gerador descobre.

A quarta coluna, `medida`, é OPCIONAL (dezembro/2026)
-----------------------------------------------------
Ela existe porque a missão "Digital · pedido no BandToGo" não é medida por cobertura de produto, e sim pela
ORIGEM DO PEDIDO (`ORIGEM_Pedido`, confirmada pela Karen em 08/12/2026): o par elegível dela não tem código
de produto nenhum.

  - cabeçalho SEM a coluna, ou célula vazia -> `produto`, que é o que outubro e novembro são. Esses arquivos
    continuam lidos byte a byte como antes: o cabeçalho é procurado por NOME, nunca por posição;
  - `medida = produto` -> `cod_produto` é código de produto (obrigatório) e o par vai para `Base.pares`;
  - `medida = origem`  -> `cod_produto` carrega o VALOR da origem (obrigatório), que este módulo não
    interpreta, e o par vai para `Base.origens`;
  - qualquer outro valor -> a linha é RECUSADA, com motivo próprio. O leitor nunca adivinha a medida.

Coluna nova e não valor sentinela de propósito: um sentinela dentro de `cod_produto` dividiria namespace com
código de produto de verdade, e um código digitado errado viraria par da Digital (ou o contrário) sem o leitor
ter como recusar nada — e recusar o ambíguo em vez de adivinhar é justamente o trabalho dele.

A missão por origem é apurada por `fontes.carregar_cobertura_origem` (ORIGEM_Pedido = 'B2B' no app Band ToGo)
e entra no cruzamento pelo mesmo caminho dos pares por produto, com o valor da origem no lugar do código. Se a
rodada NÃO tiver essa cobertura, a missão fica FORA do documento, inteira e com aviso (`cruzar`), e quem chama
não publica missão nenhuma do mês: o pilar fica "sem dados", que o painel já sabe tratar. Um zero — ou três
missões de quatro somadas contra a meta das quatro — seria pior que a ausência.

Sem a base do mês o pilar fica "sem dados" (P6): não pontua, não vira zero e não repete o número do mês
anterior. O gerador grava um `missoes.json` sem missões, com a razão, e o painel avisa.

Duas rotas, de propósito (decisão da Karen em 18/11/2026)
---------------------------------------------------------
- A **realização** vai para a **rota da chave da meta** (`CD_ROTA_Chave_Meta_SAP`), o mesmo critério do Real
  desde o PR 63.
- O **elegível** é contado na **rota do cliente** (cadastro da base de clientes): um par elegível sem venda
  nenhuma não tem chave de meta, logo não teria rota.

Por isso a contagem publicada chama-se `elegiveis_rota_cliente` e **não é denominador de nada**: a meta do
pilar é 10 por rota, fixa, e vem da configuração do painel. Como as duas rotas podem divergir, uma rota pode
receber mais realizações do que tem elegíveis; isso é **alerta** (`acima_dos_elegiveis`, que nomeia as duas
rotas), nunca erro. O invariante que vale sempre é outro, e este módulo o confere:

    soma de `rotas` + soma de `rotas_online` de TODAS as rotas == pares elegíveis cobertos no mês

Conferência de transição
------------------------
Enquanto `COMPARAR_COM_PROGRESSO_TAREFA` estiver ligado, a rodada consulta também a fonte antiga e compara rota
a rota. Divergência vira aviso (nunca derruba a rodada). A Karen desliga isto depois de novembro e dezembro.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .texto import inteiro, limpar, normalizar

# ---------------------------------------------------------------------------
# Configuração (nunca no meio da lógica)
# ---------------------------------------------------------------------------
# Pasta da base de elegíveis, montada à mão todo mês e versionada por PR. Fora de frontend/ e de api/v1/.
PASTA_BASE = Path(__file__).resolve().parent.parent / "dados" / "missoes"
# Rede de segurança da transição: consulta a fonte antiga e compara rota a rota, a cada rodada.
# Desligar depois de novembro e dezembro/2026 (decisão da Karen).
COMPARAR_COM_PROGRESSO_TAREFA = True

SEPARADOR = ";"
COLUNAS = ("missao", "cod_produto", "cod_cliente")
# Quarta coluna, OPCIONAL: como o par elegível é medido. Ausente ou vazia = "produto", que é o que outubro e
# novembro são. Valor fora de MEDIDAS derruba a linha: a medida nunca é adivinhada.
COL_MEDIDA = "medida"
MEDIDA_PRODUTO = "produto"
MEDIDA_ORIGEM = "origem"
MEDIDAS = (MEDIDA_PRODUTO, MEDIDA_ORIGEM)

# Motivos de linha ignorada (texto curto, vai para o log e para o missoes.json)
SEM_MISSAO = "missão em branco"
SEM_PRODUTO = "código de produto em branco"
SEM_CLIENTE = "código de cliente em branco ou não numérico"
SEM_ORIGEM = "valor da origem do pedido em branco"
MEDIDA_INVALIDA = f"medida fora de {' e '.join(repr(m) for m in MEDIDAS)}"
REPETIDA = "chave repetida"
FORA_DO_MES = "missão fora das que contam no mês"
CLIENTE_FORA = "cliente fora do cadastro da base, sem compra na missão"


@dataclass(frozen=True)
class Base:
    """Base de elegíveis de um mês, já conferida. `pares` são as linhas que entraram."""
    anomes: str
    arquivo: str                      # só o nome do arquivo (nunca o caminho da máquina)
    pares: tuple[tuple[str, str, int], ...] = ()     # (missão, código do produto, código do cliente)
    linhas: int = 0                   # linhas de dado lidas do arquivo (sem o cabeçalho)
    ignoradas: dict[str, int] = field(default_factory=dict)
    erro: str | None = None           # preenchido quando a base não pôde ser usada (pilar "sem dados")
    # Pares medidos pela ORIGEM do pedido (`medida = origem`): (missão, valor da origem, código do cliente).
    # Vazio em outubro e novembro, cujos arquivos não têm a coluna. Fica no fim para a construção posicional
    # de `ler_base` e dos testes continuar valendo.
    origens: tuple[tuple[str, str, int], ...] = ()

    @property
    def ok(self) -> bool:
        return self.erro is None and bool(self.pares or self.origens)

    @property
    def total_ignoradas(self) -> int:
        return sum(self.ignoradas.values())

    @property
    def produtos(self) -> list[str]:
        """Códigos de produto distintos, em ordem: é o $filter da consulta da cobertura."""
        return sorted({p for _, p, _ in self.pares})

    @property
    def valores_origem(self) -> list[str]:
        """Valores distintos da origem do pedido, em ordem: é o $filter da consulta da missão por origem."""
        return sorted({o for _, o, _ in self.origens})

    @property
    def missoes_por_origem(self) -> list[str]:
        """Missões que têm par elegível medido pela origem: são as que a cobertura por produto NÃO apura."""
        return sorted({m for m, _, _ in self.origens}, key=normalizar)

    @property
    def missoes(self) -> list[str]:
        return sorted({m for m, _, _ in self.pares + self.origens}, key=normalizar)


def _conta(d: dict, chave: str) -> None:
    d[chave] = d.get(chave, 0) + 1


def ler_base(texto: str, anomes: str, arquivo: str, contam: list[str] | None = None) -> Base:
    """Lê e confere o CSV da base (função pura: recebe o texto, não o arquivo).

    `contam`: nomes das missões que contam no mês (do painel). None = sem filtro — o gerador publica o que a
    base traz e quem escolhe o mês continua sendo quem consome (contrato do missoes.json). Linha fora da lista,
    repetida, com campo em branco ou com `medida` desconhecida é IGNORADA com aviso, sem derrubar o resto.

    A coluna `medida` é opcional e separa os pares em `pares` (por produto) e `origens` (pela origem do
    pedido). Arquivo de três colunas: toda linha é `produto`, e o resultado é o de antes, par a par.
    """
    linhas = [l for l in texto.replace("\r\n", "\n").replace("\r", "\n").split("\n") if l.strip()]
    if not linhas:
        return Base(anomes, arquivo, erro="arquivo vazio")
    cabecalho = [normalizar(c) for c in linhas[0].split(SEPARADOR)]
    faltando = [c for c in COLUNAS if normalizar(c) not in cabecalho]
    if faltando:
        return Base(anomes, arquivo, erro=f"cabeçalho sem a(s) coluna(s): {', '.join(faltando)}")
    pos = {c: cabecalho.index(normalizar(c)) for c in COLUNAS}
    # a quarta coluna é opcional: sem ela toda linha é medida por produto (outubro e novembro)
    medida_em = cabecalho.index(normalizar(COL_MEDIDA)) if normalizar(COL_MEDIDA) in cabecalho else None
    alvo = {normalizar(n) for n in contam} if contam else None

    pares: list[tuple[str, str, int]] = []
    origens: list[tuple[str, str, int]] = []
    vistos: set[tuple[str, str, str, int]] = set()
    ignoradas: dict[str, int] = {}
    for linha in linhas[1:]:
        campos = linha.split(SEPARADOR)
        if len(campos) <= max(pos.values()):
            _conta(ignoradas, "linha com menos colunas que o cabeçalho")
            continue
        missao = limpar(campos[pos["missao"]])
        produto = limpar(campos[pos["cod_produto"]])
        cliente = inteiro(campos[pos["cod_cliente"]])
        # célula vazia, ou linha mais curta que a coluna `medida`, vale como "produto": é o que o arquivo de
        # três colunas sempre foi. Medida escrita de outro jeito NÃO é adivinhada: a linha cai.
        crua = limpar(campos[medida_em]) if medida_em is not None and medida_em < len(campos) else ""
        medida = normalizar(crua).lower() if crua else MEDIDA_PRODUTO
        if not missao:
            _conta(ignoradas, SEM_MISSAO)
        elif medida not in MEDIDAS:
            _conta(ignoradas, MEDIDA_INVALIDA)
        elif not produto:
            _conta(ignoradas, SEM_PRODUTO if medida == MEDIDA_PRODUTO else SEM_ORIGEM)
        elif cliente is None:
            _conta(ignoradas, SEM_CLIENTE)
        elif alvo is not None and normalizar(missao) not in alvo:
            _conta(ignoradas, FORA_DO_MES)
        elif (chave := (medida, normalizar(missao), produto, cliente)) in vistos:
            _conta(ignoradas, REPETIDA)
        else:
            vistos.add(chave)
            (origens if medida == MEDIDA_ORIGEM else pares).append((missao, produto, cliente))
    erro = None if pares or origens else "nenhuma linha válida na base"
    return Base(anomes, arquivo, tuple(pares), len(linhas) - 1, ignoradas, erro, tuple(origens))


def carregar_base(anomes: str, pasta: Path | None = None, contam: list[str] | None = None) -> Base:
    """A base do mês em `<pasta>/AAAAMM.csv`. Arquivo ausente ou ilegível: Base com `erro` (pilar "sem dados")."""
    arquivo = (pasta or PASTA_BASE) / f"{anomes}.csv"
    if not arquivo.exists():
        return Base(anomes, arquivo.name, erro="base de elegíveis do mês não publicada")
    try:
        texto = arquivo.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as erro:
        return Base(anomes, arquivo.name, erro=f"base ilegível ({erro})")
    return ler_base(texto, anomes, arquivo.name, contam)


# ---------------------------------------------------------------------------
# Cruzamento
# ---------------------------------------------------------------------------
def cruzar(base: Base, cobertura: dict[tuple[int, str], tuple[str, bool]],
           rota_do_cliente: dict[int, str],
           cobertura_origem: dict[tuple[int, str], tuple[str, bool]] | None = None,
           ) -> tuple[list[dict], list[str], list[dict]]:
    """Cruza a base com a cobertura do mês. Função pura.

    `cobertura`: {(cliente, código do produto): (rota da META, coberto só hoje?)} — de
    fontes.carregar_cobertura_missoes. Um par aparece UMA vez: ou no realizado (até ontem) ou no online (hoje).
    `cobertura_origem`: o mesmo, com o VALOR DA ORIGEM do pedido no lugar do produto (de
    fontes.carregar_cobertura_origem), para os pares de `Base.origens`. None = a rodada não apura a origem.
    `rota_do_cliente`: {cliente: rota} do cadastro ativo (Dados.clientes). Elegível fora dele CONTA quando comprou, na
    rota da chave da meta, como no portal e no SAC (decisão da Karen em 24/12/2026); sem compra não há rota nenhuma
    para ele, e o par é ignorado, com aviso.

    Devolve (missões, avisos, acima_dos_elegiveis). Cada missão:
      {"nome", "rotas" (realizado por rota da meta), "rotas_online", "elegiveis_rota_cliente",
       "realizado", "realizado_online", "elegiveis"}
    Rota com elegíveis e nenhuma realização entra em `rotas` com 0 (participa sem nada feito); rota que não
    aparece em lugar nenhum fica DE FORA (realizado nulo para ela: "sem dados", nunca zero).

    Com `cobertura_origem`, os pares de `Base.origens` entram pelo mesmo caminho: cada par elegível conta uma
    vez, a realização vai para a rota da chave da meta e a missão sai com os mesmos campos das outras.
    SEM ela (None), missão com par elegível medido pela origem fica FORA do resultado, com aviso: a cobertura
    por produto não a apura, e publicar parte dela — ou zero — seria pior que a ausência, que o painel já trata
    como "sem dados". Vale para a missão inteira, inclusive se ela também tiver par por produto: meio número é
    número errado.
    """
    por_missao: dict[str, dict] = {}
    avisos: list[str] = []
    ignoradas: dict[str, int] = {}
    # sem a cobertura por origem, a missão medida por ela fica inteira de fora (nem zero, nem só a parte por produto)
    de_fora = set() if cobertura_origem is not None else {normalizar(m) for m in base.missoes_por_origem}
    fontes = [(base.pares, cobertura)] + ([(base.origens, cobertura_origem)] if cobertura_origem is not None else [])
    for pares, cob_da_fonte in fontes:
        for missao, medido, cliente in pares:      # `medido`: código do produto ou valor da origem
            if normalizar(missao) in de_fora:
                continue
            cob = cob_da_fonte.get((cliente, medido))
            # fora do cadastro ativo: a única rota conhecida é a da venda, que vale também como a do elegível
            rota_cliente = rota_do_cliente.get(cliente) or (cob[0] if cob else None)
            if not rota_cliente:
                _conta(ignoradas, CLIENTE_FORA)
                continue
            m = por_missao.setdefault(normalizar(missao), {
                "nome": missao, "codigo": None, "rotas": {}, "rotas_online": {},
                "elegiveis_rota_cliente": {}, "_cruzou": {}})
            _conta(m["elegiveis_rota_cliente"], rota_cliente)
            m["rotas"].setdefault(rota_cliente, 0)      # rota com elegível participa, mesmo sem realização
            if cob is None:
                continue
            rota_meta, hoje = cob
            _conta(m["rotas_online"] if hoje else m["rotas"], rota_meta)
            m["rotas"].setdefault(rota_meta, 0)    # rota que só tem online fica com realizado 0, nunca ausente
            if rota_meta != rota_cliente:
                m["_cruzou"].setdefault(rota_meta, {})
                _conta(m["_cruzou"][rota_meta], rota_cliente)

    for motivo, n in sorted(ignoradas.items()):
        avisos.append(f"Missões Guiadas: {n} linha(s) da base ignorada(s) ({motivo})")
    for nome in (base.missoes_por_origem if de_fora else []):
        avisos.append(f"Missões Guiadas: \"{nome}\" é medida pela origem do pedido, que esta rodada não apura; "
                      "ela fica fora do documento e o pilar fica \"sem dados\" (nunca zero)")

    missoes, acima = [], []
    for chave in sorted(por_missao):
        m = por_missao[chave]
        cruzou = m.pop("_cruzou")
        m["realizado"] = sum(m["rotas"].values())
        m["realizado_online"] = sum(m["rotas_online"].values())
        m["elegiveis"] = sum(m["elegiveis_rota_cliente"].values())
        for rota in sorted(set(m["rotas"]) | set(m["rotas_online"])):
            feito = m["rotas"].get(rota, 0) + m["rotas_online"].get(rota, 0)
            elegiveis = m["elegiveis_rota_cliente"].get(rota, 0)
            if feito > elegiveis:
                acima.append({"missao": m["nome"], "rota": rota, "elegiveis": elegiveis,
                              "realizado": m["rotas"].get(rota, 0), "online": m["rotas_online"].get(rota, 0),
                              "origens": [{"rota_cliente": rc, "pares": n}
                                          for rc, n in sorted(cruzou.get(rota, {}).items())]})
        missoes.append(m)
    for a in acima:
        de = ", ".join(f"{o['rota_cliente']} ({o['pares']})" for o in a["origens"]) or "origem desconhecida"
        avisos.append(f"Missões Guiadas: a rota {a['rota']} recebeu {a['realizado'] + a['online']} realização(ões) "
                      f"de \"{a['missao']}\" e tem {a['elegiveis']} elegível(is) próprio(s); "
                      f"vieram da(s) rota(s) do cliente: {de}")
    return missoes, avisos, acima


def conferir_invariante(missoes: list[dict], base: Base, cobertura: dict,
                        cobertura_origem: dict | None = None) -> list[str]:
    """O invariante que vale sempre, qualquer que seja a rota: realizado + online de TODAS as rotas = pares
    elegíveis cobertos no mês. Devolve avisos (vazio quando fecha).

    Os pares medidos pela origem entram pela `cobertura_origem`, a mesma que `cruzar` recebeu: numa missão
    por origem o par elegível é (missão, valor da origem, cliente)."""
    avisos = []
    cob_org = cobertura_origem or {}
    for m in missoes:
        nome = normalizar(m["nome"])
        feito = m["realizado"] + m["realizado_online"]
        cobertos = (sum(1 for missao, produto, cliente in base.pares
                        if normalizar(missao) == nome and (cliente, produto) in cobertura)
                    + sum(1 for missao, origem, cliente in base.origens
                          if normalizar(missao) == nome and (cliente, origem) in cob_org))
        if feito != cobertos:
            avisos.append(f"Missões Guiadas: \"{m['nome']}\" soma {feito} realização(ões) por rota, mas {cobertos} "
                          f"par(es) elegível(is) estão cobertos no mês (os dois deveriam ser iguais)")
    return avisos


def conferir_invariante_origem(missoes: list[dict], base: Base, cobertura_origem: dict | None) -> list[str]:
    """O invariante da missão medida pela ORIGEM do pedido (a Digital de dezembro/2026). São dois, e o segundo
    é justamente o que o invariante por produto não sabe exigir. Devolve avisos (vazio quando fecha).

      (a) realizado + online de TODAS as rotas == clientes elegíveis DISTINTOS cobertos com aquela origem;
      (b) a missão tem UM par elegível por cliente, isto é, nenhum cliente com dois valores de origem.

    (b) é o "um cliente conta uma vez só" (P4) escrito onde ele pode quebrar. Numa missão por produto o mesmo
    cliente conta duas vezes de direito — são dois produtos, duas compras. Aqui não há produto para separar:
    dois pares do mesmo cliente contariam a MESMA positivação duas vezes, e o leitor da base só derruba o par
    repetido quando a origem também é a mesma. Por isso (a) fala em clientes distintos, não em pares: se (b)
    quebrar, (a) acusa.

    Sem `cobertura_origem` não há o que conferir: a missão nem entra no documento (ver `cruzar`).
    """
    if cobertura_origem is None:
        return []
    avisos = []
    for m in missoes:
        nome = normalizar(m["nome"])
        pares = [(o, c) for missao, o, c in base.origens if normalizar(missao) == nome]
        if not pares:
            continue
        clientes = {c for _, c in pares}
        if len(pares) != len(clientes):
            avisos.append(f"Missões Guiadas: \"{m['nome']}\" é medida pela origem do pedido e tem {len(pares)} "
                          f"par(es) elegível(is) para {len(clientes)} cliente(s) distinto(s); um cliente com duas "
                          "origens contaria a mesma positivação duas vezes")
        feito = m["realizado"] + m["realizado_online"]
        cobertos = len({c for o, c in pares if (c, o) in cobertura_origem})
        if feito != cobertos:
            avisos.append(f"Missões Guiadas: \"{m['nome']}\" soma {feito} realização(ões) por rota, mas {cobertos} "
                          "cliente(s) elegível(is) distinto(s) estão cobertos com a origem no mês (os dois "
                          "deveriam ser iguais)")
    return avisos


# ---------------------------------------------------------------------------
# Rede de segurança da transição
# ---------------------------------------------------------------------------
def comparar(missoes: list[dict], progresso: list[dict] | None, fonte: str) -> dict | None:
    """Compara o realizado por rota do cruzamento com o da fonte antiga, missão a missão (pelo nome
    normalizado). Só leitura: nunca muda os números e nunca derruba a rodada. None = fonte antiga ausente.

    De quebra, preenche o `codigo` de cada missão, que a base de elegíveis não traz.
    """
    if progresso is None:
        return None
    antigo = {normalizar(p.get("nome")): p for p in progresso}
    saida = {"fonte": fonte, "missoes": [], "rotas_diferentes": 0}
    for m in missoes:
        p = antigo.get(normalizar(m["nome"]))
        if p is None:
            saida["missoes"].append({"nome": m["nome"], "encontrada": False})
            continue
        m["codigo"] = p.get("codigo")
        rotas_p = {r: v for r, v in (p.get("rotas") or {}).items()}
        difs = {}
        for rota in sorted(set(m["rotas"]) | set(rotas_p)):
            novo, velho = m["rotas"].get(rota, 0), rotas_p.get(rota, 0)
            if novo != velho:
                difs[rota] = [novo, velho]
        saida["rotas_diferentes"] += len(difs)
        saida["missoes"].append({"nome": m["nome"], "codigo": p.get("codigo"), "encontrada": True,
                                 "total": m["realizado"], "total_anterior": p.get("realizado"),
                                 "rotas_diferentes": len(difs), "rotas": difs})
    return saida


def avisos_da_comparacao(comparacao: dict | None) -> list[str]:
    """Avisos da rede de segurança, para o log e para o index.json. Nunca derruba a rodada."""
    if not comparacao:
        return []
    avisos = []
    for m in comparacao["missoes"]:
        if not m.get("encontrada"):
            avisos.append(f"Missões Guiadas: \"{m['nome']}\" não existe na fonte antiga ({comparacao['fonte']}): "
                          "sem comparação para ela")
        elif m.get("rotas_diferentes"):
            avisos.append(f"Missões Guiadas: \"{m['nome']}\" diverge da fonte antiga em {m['rotas_diferentes']} "
                          f"rota(s) (total {m['total']} x {m['total_anterior']})")
    return avisos


def bloco_base(base: Base) -> dict:
    """Bloco `base` do missoes.json: só o nome do arquivo e contagens — nunca cliente, produto ou caminho."""
    bloco = {"arquivo": base.arquivo, "anomes": base.anomes, "linhas": base.linhas,
             "pares": len(base.pares), "ignoradas": base.total_ignoradas,
             "motivos": dict(sorted(base.ignoradas.items())), "erro": base.erro}
    if base.origens:   # só quando a base tem par por origem: outubro e novembro saem exatamente como antes
        bloco["pares_origem"] = len(base.origens)
    return bloco
