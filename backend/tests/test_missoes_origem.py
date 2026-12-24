"""Missão Guiada medida pela ORIGEM DO PEDIDO (a "Digital · pedido no BandToGo" de dezembro/2026), sem rede.

A missão não é apurada por cobertura de produto: o par elegível dela não tem código de produto, e a realização
é a POSITIVAÇÃO do cliente no mês com aquela origem (ORIGEM_Pedido = 'B2B' no app Band ToGo, confirmado pela
Karen em 08/12/2026). A coluna `medida` da base separa os dois tipos de par (etapa 37, parte 1); aqui está a
consulta (`fontes.carregar_cobertura_origem`), o cruzamento (`missoes.cruzar` com as DUAS coberturas), o
invariante próprio dela (`missoes.conferir_invariante_origem`) e o tudo-ou-nada do gerador (`_missoes`).

Fixtures sintéticas: missões, clientes, rotas e valores de origem fictícios. Nenhum código real, nenhum valor
real de origem.

Cenário (duas missões, uma por produto e uma por origem):
  "Missão Alfa"    (produto): P1 x 9001 (rota R1), P1 x 9002 (rota R1)
  "Missão Digital" (origem):  ORIG_FICT x 9001 (rota R1), ORIG_FICT x 9003 (rota R2)
  cobertura por produto: (9001, P1) realizado em R1
  cobertura por origem:  (9001, ORIG_FICT) realizado em R1, (9003, ORIG_FICT) só hoje em R2
"""
import importlib.util
import logging
import sys
import types
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from gerador import fontes  # noqa: E402
from gerador import mapeamento as M  # noqa: E402
from gerador import missoes as gm  # noqa: E402
from tests.falso import ConsultaFalsa  # noqa: E402

_spec = importlib.util.spec_from_file_location("gerar", Path(__file__).resolve().parent.parent / "scripts" / "gerar.py")
gerar = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gerar)

CM = M.ColMeta
ANOMES = "202612"
ORIG = "ORIG_FICT"
CAB = "missao;cod_produto;cod_cliente;medida"
CSV = "\n".join([CAB,
                 "Missão Alfa;P1;9001;produto",
                 "Missão Alfa;P1;9002;produto",
                 f"Missão Digital;{ORIG};9001;origem",
                 f"Missão Digital;{ORIG};9003;origem"])
ROTAS = {9001: "R1", 9002: "R1", 9003: "R2"}
COB_PRODUTO = {(9001, "P1"): ("R1", False)}
COB_ORIGEM = {(9001, ORIG): ("R1", False), (9003, ORIG): ("R2", True)}


def base(texto=CSV, contam=None) -> gm.Base:
    return gm.ler_base(texto, ANOMES, f"{ANOMES}.csv", contam)


def por_nome(missoes: list[dict]) -> dict[str, dict]:
    return {m["nome"]: m for m in missoes}


def _linha(rota, cliente, origem, real=0, online=0):
    """Linha do AM_FAT_BND_ANALISE_META como o modelo a devolve, com uma coluna de dado pessoal a mais para os
    testes do $select provarem que ela NÃO é pedida."""
    return {CM.META_ROTA: rota, CM.CLIENTE: cliente, CM.ORIGEM: origem, CM.COB_REAL: real,
            CM.COB_ONLINE: online, CM.META_ANOMES: ANOMES, "CNPJ_CPF_Clien": "00000000000"}


# ---------------------------------------------------------------- consulta da positivação por origem
class TestConsulta(unittest.TestCase):
    def cons(self, linhas):
        return ConsultaFalsa({M.OBJ_META: linhas})

    def test_cliente_positivado_entra_com_a_rota_da_chave_da_meta(self):
        cons = self.cons([_linha("R1", "9001", ORIG, real=1), _linha("R2", "9003", ORIG, online=1)])
        cob = fontes.carregar_cobertura_origem(cons, ANOMES, [ORIG], {9001, 9003})
        self.assertEqual(cob, {(9001, ORIG): ("R1", False), (9003, ORIG): ("R2", True)})

    def test_realizado_tem_precedencia_sobre_o_online_no_mesmo_cliente(self):
        """Real e Online são disjuntos: o cliente conta UMA vez, e no Real (como na cobertura por produto)."""
        cons = self.cons([_linha("R1", "9001", ORIG, online=1), _linha("R1", "9001", ORIG, real=1)])
        self.assertEqual(fontes.carregar_cobertura_origem(cons, ANOMES, [ORIG], {9001}),
                         {(9001, ORIG): ("R1", False)})

    def test_cliente_fora_dos_elegiveis_nao_entra(self):
        cons = self.cons([_linha("R1", "9999", ORIG, real=1)])
        self.assertEqual(fontes.carregar_cobertura_origem(cons, ANOMES, [ORIG], {9001}), {})

    def test_cliente_sem_positivacao_nao_entra(self):
        cons = self.cons([_linha("R1", "9001", ORIG)])
        self.assertEqual(fontes.carregar_cobertura_origem(cons, ANOMES, [ORIG], {9001}), {})

    def test_outro_valor_de_origem_fica_fora(self):
        cons = self.cons([_linha("R1", "9001", "ORIG_OUTRA", real=1)])
        self.assertEqual(fontes.carregar_cobertura_origem(cons, ANOMES, [ORIG], {9001}), {})

    def test_consulta_estreita_so_com_as_colunas_necessarias(self):
        cons = self.cons([_linha("R1", "9001", ORIG, real=1)])
        fontes.carregar_cobertura_origem(cons, ANOMES, [ORIG], {9001})
        (objeto, select, filtro), = cons.chamadas
        self.assertEqual(objeto, M.OBJ_META)
        self.assertEqual(set(select), {CM.META_ROTA, CM.CLIENTE, CM.ORIGEM, CM.COB_REAL, CM.COB_ONLINE})
        self.assertNotIn("CNPJ", str(select))           # o modelo tem dado pessoal: nada que não se use
        self.assertNotIn(CM.PRODUTO, select)            # a missão não é medida por produto
        self.assertIn(ANOMES, filtro)
        self.assertIn(ORIG, filtro)
        self.assertNotIn("9001", filtro)                # o recorte dos elegíveis é em Python: UMA chamada

    def test_uma_chamada_por_rodada_qualquer_que_seja_o_numero_de_elegiveis(self):
        cons = self.cons([_linha("R1", str(9000 + i), ORIG, real=1) for i in range(40)])
        cob = fontes.carregar_cobertura_origem(cons, ANOMES, [ORIG], {9000 + i for i in range(40)})
        self.assertEqual(len(cob), 40)
        self.assertEqual(len(cons.chamadas), 1)

    def test_filtro_de_uma_rota(self):
        cons = self.cons([_linha("R1", "9001", ORIG, real=1), _linha("R2", "9003", ORIG, real=1)])
        cob = fontes.carregar_cobertura_origem(cons, ANOMES, [ORIG], {9001, 9003}, rota="R1")
        self.assertEqual(cob, {(9001, ORIG): ("R1", False)})
        self.assertIn("R1", cons.chamadas[0][2])

    def test_sem_a_coluna_no_modelo_devolve_none(self):
        cons = self.cons([{CM.META_ROTA: "R1", CM.CLIENTE: "9001", CM.COB_REAL: 1}])
        with self.assertLogs("gerador.fontes", "WARNING"):
            self.assertIsNone(fontes.carregar_cobertura_origem(cons, ANOMES, [ORIG], {9001}))

    def test_sem_origem_ou_sem_elegivel_nao_consulta(self):
        cons = self.cons([])
        self.assertEqual(fontes.carregar_cobertura_origem(cons, ANOMES, [], {9001}), {})
        self.assertEqual(fontes.carregar_cobertura_origem(cons, ANOMES, [ORIG], set()), {})
        self.assertEqual(cons.chamadas, [])


# ---------------------------------------------------------------- cruzamento com as duas coberturas
class TestCruzamento(unittest.TestCase):
    def cruzar(self, cob_origem=None, cobertura=None, texto=CSV, rotas=None):
        return gm.cruzar(base(texto), COB_PRODUTO if cobertura is None else cobertura,
                         rotas or ROTAS, COB_ORIGEM if cob_origem is None else cob_origem)

    def test_as_duas_medidas_entram_no_mesmo_documento(self):
        missoes, avisos, acima = self.cruzar()
        self.assertEqual(sorted(m["nome"] for m in missoes), ["Missão Alfa", "Missão Digital"])
        alfa, digital = por_nome(missoes)["Missão Alfa"], por_nome(missoes)["Missão Digital"]
        self.assertEqual((alfa["realizado"], alfa["realizado_online"]), (1, 0))
        self.assertEqual((digital["realizado"], digital["realizado_online"]), (1, 1))
        self.assertEqual(digital["rotas"], {"R1": 1, "R2": 0})
        self.assertEqual(digital["rotas_online"], {"R2": 1})
        self.assertEqual(digital["elegiveis_rota_cliente"], {"R1": 1, "R2": 1})
        self.assertEqual((avisos, acima), ([], []))

    def test_a_missao_por_origem_conta_o_cliente_uma_vez_so(self):
        """Real e Online são disjuntos: o par (cliente, origem) está num dos dois, nunca nos dois."""
        digital = por_nome(self.cruzar()[0])["Missão Digital"]
        soma_real = sum(digital["rotas"].values())
        soma_online = sum(digital["rotas_online"].values())
        self.assertEqual((soma_real, soma_online), (1, 1))
        self.assertEqual(soma_real + soma_online, len({cliente for cliente, _ in COB_ORIGEM}))

    def test_cliente_sem_positivacao_fica_com_zero_na_rota_dele_nunca_ausente(self):
        digital = por_nome(self.cruzar(cob_origem={})[0])["Missão Digital"]
        self.assertEqual(digital["rotas"], {"R1": 0, "R2": 0})
        self.assertEqual((digital["realizado"], digital["realizado_online"]), (0, 0))

    def test_realizacao_vai_para_a_rota_da_chave_da_meta_e_o_elegivel_fica_na_do_cliente(self):
        missoes, avisos, acima = self.cruzar(cob_origem={(9003, ORIG): ("R7", False)})
        digital = por_nome(missoes)["Missão Digital"]
        self.assertEqual(digital["rotas"], {"R1": 0, "R2": 0, "R7": 1})
        self.assertEqual(digital["elegiveis_rota_cliente"], {"R1": 1, "R2": 1})
        self.assertEqual([a["rota"] for a in acima], ["R7"])
        self.assertIn("R7", avisos[0])
        self.assertIn("R2", avisos[0])      # o alerta nomeia as DUAS rotas, como na cobertura por produto

    def test_cliente_fora_do_cadastro_e_sem_pedido_e_ignorado_com_aviso(self):
        rotas = {k: v for k, v in ROTAS.items() if k != 9003}
        missoes, avisos, _ = self.cruzar(cob_origem={}, rotas=rotas)
        digital = por_nome(missoes)["Missão Digital"]
        self.assertEqual(digital["elegiveis_rota_cliente"], {"R1": 1})
        self.assertEqual(len(avisos), 1)
        self.assertIn(gm.CLIENTE_FORA, avisos[0])


# ---------------------------------------------------------------- invariantes
class TestInvariantes(unittest.TestCase):
    def cruzado(self, cob_origem=None):
        return gm.cruzar(base(), COB_PRODUTO, ROTAS, COB_ORIGEM if cob_origem is None else cob_origem)[0]

    def test_o_invariante_geral_fecha_com_as_duas_coberturas(self):
        missoes = self.cruzado()
        self.assertEqual(gm.conferir_invariante(missoes, base(), COB_PRODUTO, COB_ORIGEM), [])
        total = sum(m["realizado"] + m["realizado_online"] for m in missoes)
        self.assertEqual(total, len(COB_PRODUTO) + len(COB_ORIGEM))

    def test_o_invariante_da_origem_fecha(self):
        self.assertEqual(gm.conferir_invariante_origem(self.cruzado(), base(), COB_ORIGEM), [])

    def test_o_invariante_da_origem_acusa_quando_a_soma_nao_fecha(self):
        missoes = self.cruzado()
        por_nome(missoes)["Missão Digital"]["realizado"] = 9
        avisos = gm.conferir_invariante_origem(missoes, base(), COB_ORIGEM)
        self.assertEqual(len(avisos), 1)
        self.assertIn("Missão Digital", avisos[0])
        self.assertIn("distinto", avisos[0])

    def test_o_invariante_da_origem_acusa_cliente_com_duas_origens(self):
        """O que o invariante por produto não sabe exigir: sem produto para separar, dois pares do mesmo cliente
        contariam a MESMA positivação duas vezes (o leitor só derruba o par quando a origem também é igual)."""
        texto = CSV + "\nMissão Digital;ORIG_OUTRA;9003;origem"
        b = base(texto)
        self.assertEqual(b.ignoradas, {})                       # a base passa: a repetição é por cliente
        cob = {**COB_ORIGEM, (9003, "ORIG_OUTRA"): ("R2", False)}
        missoes = gm.cruzar(b, COB_PRODUTO, ROTAS, cob)[0]
        digital = por_nome(missoes)["Missão Digital"]
        self.assertEqual(digital["realizado"] + digital["realizado_online"], 3)   # 9003 contou duas vezes
        avisos = gm.conferir_invariante_origem(missoes, b, cob)
        self.assertEqual(len(avisos), 2)                        # (b) o par a mais e (a) a soma que não fecha
        self.assertIn("duas origens", avisos[0])
        self.assertIn("3 par", avisos[0])
        self.assertIn("2 cliente", avisos[0])
        # o invariante GERAL não acusa nada: por par, a conta fecha — é exatamente o ponto cego
        self.assertEqual(gm.conferir_invariante(missoes, b, COB_PRODUTO, cob), [])

    def test_a_missao_por_produto_nao_e_conferida_pelo_invariante_da_origem(self):
        avisos = gm.conferir_invariante_origem(self.cruzado(), base(), COB_ORIGEM)
        self.assertEqual(avisos, [])
        so_produto = gm.cruzar(base("\n".join([CAB, "Missão Alfa;P1;9001;produto"])), COB_PRODUTO, ROTAS, {})[0]
        self.assertEqual(gm.conferir_invariante_origem(so_produto, base(), {}), [])

    def test_sem_cobertura_por_origem_nao_ha_o_que_conferir(self):
        self.assertEqual(gm.conferir_invariante_origem(self.cruzado(cob_origem={}), base(), None), [])


# ---------------------------------------------------------------- tudo-ou-nada do gerador
class TestGeradorTudoOuNada(unittest.TestCase):
    """`scripts/gerar.py` -> `_missoes`: mês cuja base tem par por origem precisa das DUAS coberturas. Sem a da
    origem, NADA é publicado — nem as missões por produto: o painel somaria três missões de quatro contra a meta
    das quatro e o número pareceria certo. Sem documento o pilar fica "sem dados" (etapa 36)."""

    def setUp(self):
        self.pasta = Path(__file__).resolve().parent / "_tmp_missoes_origem"
        self.pasta.mkdir(exist_ok=True)
        (self.pasta / f"{ANOMES}.csv").write_text(CSV, encoding="utf-8")
        self.dados = types.SimpleNamespace(
            cal=types.SimpleNamespace(anomes=ANOMES),
            clientes=[types.SimpleNamespace(pv=pv, rota=rota) for pv, rota in ROTAS.items()])

    def tearDown(self):
        for f in self.pasta.iterdir():
            f.unlink()
        self.pasta.rmdir()

    def rodar(self, linhas):
        cons = ConsultaFalsa({M.OBJ_META: linhas})
        return gerar._missoes(cons, self.dados, {}, None, logging.getLogger("teste"),
                              pasta_base=self.pasta, anomes=ANOMES)

    def completas(self):
        """Linhas do modelo com as duas coberturas: a por produto e a por origem."""
        return [{CM.META_ROTA: "R1", CM.CLIENTE: "9001", CM.PRODUTO: "P1", CM.ORIGEM: ORIG,
                 CM.COB_REAL: 1, CM.COB_ONLINE: 0, CM.META_ANOMES: ANOMES},
                {CM.META_ROTA: "R2", CM.CLIENTE: "9003", CM.PRODUTO: "P2", CM.ORIGEM: ORIG,
                 CM.COB_REAL: 0, CM.COB_ONLINE: 1, CM.META_ANOMES: ANOMES}]

    def test_com_as_duas_coberturas_o_documento_sai_com_as_duas_missoes(self):
        doc, avisos = self.rodar(self.completas())
        self.assertIsNotNone(doc)
        self.assertEqual(doc["anomes"], ANOMES)
        self.assertEqual({m["nome"]: m["realizado"] + m["realizado_online"] for m in doc["missoes"]},
                         {"Missão Alfa": 1, "Missão Digital": 2})
        self.assertEqual(doc["base"]["pares_origem"], 2)
        self.assertEqual([a for a in avisos if "origem do pedido" in a], [])

    def test_sem_a_coluna_da_origem_no_modelo_nada_e_publicado(self):
        sem_origem = [{k: v for k, v in l.items() if k != CM.ORIGEM} for l in self.completas()]
        with self.assertLogs("gerador.fontes", "WARNING"):
            doc, avisos = self.rodar(sem_origem)
        self.assertIsNone(doc, "a missão por produto foi publicada sozinha contra a meta das duas")
        self.assertEqual(len(avisos), 1)
        self.assertIn("origem do pedido", avisos[0])
        self.assertIn("sem dados", avisos[0])
