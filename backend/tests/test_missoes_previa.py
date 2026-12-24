"""Missões Guiadas na regravação de um mês em PRÉVIA (etapa 38), com um Datasphere falso e sem rede.

A etapa 36 fez o painel LER o realizado das Missões de um mês fechado no bloco `missoes` do
`fechado/AAAAMM.json` e preservá-lo; ninguém, porém, o ESCREVIA para um mês que já virou — a reconsulta de um mês
em prévia (`scripts/gerar.py` -> `montar_mes`) trazia só o volume. Aqui a reconsulta refaz também o cruzamento
base de elegíveis x cobertura DAQUELE MÊS.

A armadilha, e o motivo da etapa: o documento é de um mês PASSADO e não pode encostar no dicionário da rodada, que
é o que vai para o `api/v1/missoes.json` publicado. Se encostasse, o painel mostraria o realizado do mês passado
como se fosse o do mês corrente, para todo mundo.

Fixtures sintéticas: gerência, rotas, supervisões, clientes, produtos e missões fictícios.

Cenário (gerência "Gc. G1", agrupador Sucos):
  rota R1 (Sv. G1.1): clientes 9001 e 9002  |  rota R2 (Sv. G1.2): cliente 9003
  base de elegíveis dos dois meses: "Missão Alfa" P1 x 9001 e 9002; "Missão Beta" P2 x 9003
  cobertura de OUTUBRO:  só (9001, P1)                  -> Alfa 1 em R1, Beta 0
  cobertura de NOVEMBRO: (9001, P1), (9002, P1), (9003, P2) -> Alfa 2 em R1, Beta 1 em R2
Os dois documentos são, de propósito, distinguíveis pelo número: 1 realização em outubro, 3 em novembro.
"""
import importlib.util
import json
import logging
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from gerador import fechado, fontes, saida  # noqa: E402
from gerador import mapeamento as M  # noqa: E402
from gerador import missoes as gm  # noqa: E402
from tests.falso import ConsultaFalsa  # noqa: E402

_spec = importlib.util.spec_from_file_location("gerar", Path(__file__).resolve().parent.parent / "scripts" / "gerar.py")
gerar = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gerar)

CM = M.ColMeta
GC = "Gc. G1"
SNAP = "v1/fechado/202610.json"
CABECALHO = "missao;cod_produto;cod_cliente"
CSV = "\n".join([CABECALHO, "Missão Alfa;P1;9001", "Missão Alfa;P1;9002", "Missão Beta;P2;9003"])
ROTA_DO_CLIENTE = {9001: "R1", 9002: "R1", 9003: "R2"}
# cobertura por mês: (cliente, produto, rota da meta)
COBERTOS = {"202610": [(9001, "P1", "R1")],
            "202611": [(9001, "P1", "R1"), (9002, "P1", "R1"), (9003, "P2", "R2")]}


def _fato(anomes, rota, pv, produto="P1", ag="Sucos", vol=0.0, cob=0, cob_online=0,
          fonte="Basis", situacao="Inc. e Exp.", nf="Acertado", **extra):
    return {CM.ANOMES: anomes, CM.ROTA: rota, CM.GC: GC, CM.GC_COMERCIAL: GC, CM.CLIENTE: str(pv),
            CM.AGRUPADOR: ag, CM.PRODUTO: produto, CM.DATA: f"{anomes[:4]}-{anomes[4:]}-10",
            CM.FONTE: fonte, CM.SITUACAO_PEDIDO: situacao, CM.NF_STATUS: nf,
            CM.META_ANOMES: anomes, CM.META_ROTA: rota, CM.META_AGRUPADOR: ag,
            CM.VOL_MES: vol, CM.COB_REAL: cob, CM.COB_ONLINE: cob_online, **extra}


def _meta(anomes, rota, volume, cobertura, ag="Sucos"):
    return {CM.ANOMES: anomes, CM.META_ANOMES: anomes, CM.META_ROTA: rota, CM.META_AGRUPADOR: ag,
            CM.META_VOLUME: volume, CM.META_COBERTURA: cobertura}


def _cliente(pv, rota, sv):
    B = M.ColBase
    return {B.ROTA: rota, B.CLIENTE: str(pv), B.NOME: f"Cliente {pv}", B.SEGMENTO: "Boteco", B.GC: GC,
            B.SUPERVISOR: sv, B.NOME_SUPERVISOR: f"Nome {sv}", B.VENDEDOR: f"Vend {rota}",
            B.QUANTIDADE: 1, "FL_CORRENTE": "S", "STATUS_CLIENTE": "Ativo"}


def _dia(data, total, dia, restantes):
    C = M.ColCalendario
    return {C.DATA: data, C.DIAS_UTEIS_MES: total, C.DIA_UTIL: dia, C.DIAS_RESTANTES: restantes}


def cenario() -> ConsultaFalsa:
    """Outubro e novembro com meta, Real e cobertura; nenhum pedido de hoje (online zero)."""
    metas, fatos = [], []
    for anomes, vol in (("202610", 100.0), ("202611", 120.0)):
        metas += [_meta(anomes, "R1", vol, 2.0), _meta(anomes, "R2", vol / 2, 1.0)]
        # Real: o mesmo volume nos dois meses (a validação compara o mês regravado com o snapshot anterior)
        fatos += [_fato(anomes, "R1", 9001, vol=60.0), _fato(anomes, "R2", 9003, vol=30.0)]
        # linhas da curva e dos pedidos de hoje: só para as colunas existirem no $metadata do modelo falso
        fatos += [_fato(anomes, "R1", 9001, fonte="Meta NEG", situacao="Meta NEG", nf="Meta Neg",
                        **{CM.META_NEG: 40.0, CM.META_RECUPERAVEL: 0.0}),
                  _fato(anomes, "R1", 9001, fonte="WF Online", **{CM.VOL_ONLINE: 0.0})]
        for pv, produto, rota in COBERTOS[anomes]:
            fatos.append(_fato(anomes, rota, pv, produto=produto, cob=1))
    base = [_cliente(9001, "R1", "Sv. G1.1"), _cliente(9002, "R1", "Sv. G1.1"), _cliente(9003, "R2", "Sv. G1.2")]
    cal = [_dia("2026-10-30", 22, 22, 0), _dia("2026-11-03", 20, 1, 19), _dia("2026-11-20", 20, 14, 6)]
    return ConsultaFalsa({M.OBJ_META: metas + fatos, M.OBJ_BASE_CLIENTE: base, M.OBJ_CALENDARIO: cal},
                         tipos={M.OBJ_META: {CM.DATA: "Edm.Date"}})


class Rodada(unittest.TestCase):
    """gerar.main() de ponta a ponta contra o Datasphere falso (sem rede, sem --simulado)."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.pasta = Path(self._tmp.name)
        self.destino = self.pasta / "api"
        self.ajustes = self.pasta / "ajustes.json"
        self.bases = self.pasta / "missoes"
        self.bases.mkdir()
        self.cons = cenario()

    def tearDown(self):
        M.incluir_agrupadores([])
        for h in list(logging.getLogger().handlers):   # gerar.main abre o log em saida/logs/
            h.close()
            logging.getLogger().removeHandler(h)
        self._tmp.cleanup()

    def publicar_base(self, *meses: str, texto: str = CSV):
        for m in meses:
            (self.bases / f"{m}.csv").write_text(texto, encoding="utf-8")

    def rodar(self, hoje: str) -> int:
        cfg = types.SimpleNamespace(space="SPACE_FALSO", objeto=M.OBJ_META)
        argv = ["gerar.py", "--forcar", "--hoje", hoje, "--saida", str(self.destino),
                "--ajustes", str(self.ajustes), "--base-missoes", str(self.bases)]
        with mock.patch.object(sys, "argv", argv), \
             mock.patch.dict("os.environ", {"GITHUB_OUTPUT": ""}), \
             mock.patch("odata.config.carregar_config", return_value=cfg), \
             mock.patch("gerador.consulta.Consulta", side_effect=lambda *a, **k: self.cons):
            return gerar.main()

    def ler(self, rel: str):
        return saida.ler(self.destino / rel)

    def consultas_de_cobertura(self, anomes: str) -> list[tuple]:
        """Chamadas da consulta da cobertura por cliente x PRODUTO (a das Missões) daquele mês."""
        return [c for c in self.cons.chamadas if CM.PRODUTO in c[1] and CM.COB_REAL in c[1] and anomes in (c[2] or "")]

    def preparar_outubro_em_previa(self, *, com_bloco: bool = False) -> None:
        """Rodada no fechamento de outubro, deixando o snapshot em prévia. Sem `com_bloco`, o arquivo fica como os
        que o gerador gravou antes da etapa 36: sem o bloco `missoes` nenhum (é o caso real de novembro/26)."""
        self.assertEqual(self.rodar("2026-11-03"), 0)
        snap = self.ler(SNAP)
        self.assertEqual(snap["anomes"], "202610")
        self.assertFalse(snap["fechamento_final"])
        if not com_bloco:
            snap.pop("missoes", None)
            saida.gravar(self.destino / SNAP, snap)
            self.assertNotIn("missoes", self.ler(SNAP))


class TestRodadaCompleta(Rodada):
    def test_a_regravacao_do_mes_em_previa_refaz_o_cruzamento_daquele_mes(self):
        """O caso da etapa: novembro (aqui, outubro) se recompõe sozinho na carga completa seguinte."""
        self.publicar_base("202610", "202611")
        self.preparar_outubro_em_previa()

        self.assertEqual(self.rodar("2026-11-20"), 0)
        snap = self.ler(SNAP)
        self.assertEqual(snap["anomes"], "202610")
        bloco = snap["missoes"]
        self.assertEqual(bloco["anomes"], "202610")
        self.assertEqual({m["nome"]: m["realizado"] for m in bloco["missoes"]},
                         {"Missão Alfa": 1, "Missão Beta": 0})
        self.assertEqual([m["rotas"] for m in bloco["missoes"]], [{"R1": 1}, {"R2": 0}])
        self.assertEqual(bloco["base"]["anomes"], "202610")
        self.assertEqual(bloco["fonte"], "cobertura")

    def test_o_missoes_json_publicado_continua_sendo_o_do_mes_de_referencia(self):
        """ARMADILHA PRINCIPAL: o documento do mês passado nunca pode encostar no dicionário da rodada."""
        self.publicar_base("202610", "202611")
        self.preparar_outubro_em_previa()
        self.assertEqual(self.rodar("2026-11-20"), 0)

        publicado = self.ler("v1/missoes.json")
        self.assertEqual(publicado["anomes"], "202611", "o missoes.json publicado virou o do mês passado")
        self.assertEqual({m["nome"]: m["realizado"] for m in publicado["missoes"]},
                         {"Missão Alfa": 2, "Missão Beta": 1})
        self.assertEqual(self.ler("v1/index.json")["mes_referencia"]["anomes"], "202611")
        # e o bloco do snapshot é o do mês DELE, com números diferentes do publicado
        bloco = self.ler(SNAP)["missoes"]
        self.assertEqual(bloco["anomes"], "202610")
        self.assertNotEqual(bloco["missoes"], publicado["missoes"])

    def test_base_do_mes_em_previa_ausente_nao_grava_bloco_nem_apaga_o_que_existe(self):
        """Regra de ouro: nada parcial. Sem a base daquele mês, o snapshot fica com o bloco que já tinha."""
        self.publicar_base("202610", "202611")
        self.preparar_outubro_em_previa(com_bloco=True)
        guardado = self.ler(SNAP)["missoes"]
        self.assertEqual(guardado["anomes"], "202610")
        (self.bases / "202610.csv").unlink()

        self.assertEqual(self.rodar("2026-11-20"), 0)
        self.assertEqual(self.ler(SNAP)["missoes"], guardado, "o bloco guardado foi apagado ou trocado")
        avisos = self.ler("v1/index.json")["avisos"]
        self.assertTrue(any("202610" in a and "não publicada" in a for a in avisos), avisos)
        # e o publicado, do mês de referência, continua lá
        self.assertEqual(self.ler("v1/missoes.json")["anomes"], "202611")

    def test_sem_a_base_de_nenhum_mes_o_snapshot_nao_ganha_bloco(self):
        self.preparar_outubro_em_previa()
        self.assertEqual(self.rodar("2026-11-20"), 0)
        self.assertNotIn("missoes", self.ler(SNAP))
        # o mês de referência continua publicando o documento SEM missões, com a razão (P6)
        publicado = self.ler("v1/missoes.json")
        self.assertEqual((publicado["anomes"], publicado["missoes"]), ("202611", []))
        self.assertIn("não publicada", publicado["base"]["erro"])

    def test_falha_da_consulta_mantem_o_arquivo_e_avisa_no_index_sem_a_url(self):
        """22 a 24/12/2026: a consulta falhou por dois dias e só o log dizia; o index.json agora avisa."""
        self.publicar_base("202611")
        self.assertEqual(self.rodar("2026-11-20"), 0)
        antes = (self.destino / "v1/missoes.json").read_bytes()
        with mock.patch.object(fontes, "carregar_cobertura_missoes",
                               side_effect=RuntimeError("HTTP 400 ao chamar https://exemplo.invalid/x")):
            self.assertEqual(self.rodar("2026-11-20"), 0)
        self.assertEqual((self.destino / "v1/missoes.json").read_bytes(), antes)
        avisos = self.ler("v1/index.json")["avisos"]
        self.assertTrue(any("não atualizadas nesta rodada" in t for t in avisos), avisos)
        self.assertFalse(any("http" in t.lower() for t in avisos), avisos)

    def test_mes_selado_continua_sem_bloco_e_nao_e_consultado(self):
        """`regravar` sai na hora num mês selado — e `em_previa` nem o lista, então não há consulta nenhuma.

        O arquivo sem o bloco é o de um mês selado ANTES da etapa 36 (o selo é definitivo: nem o cruzamento novo
        entra nele). Daí a ordem do PR: o selo de um mês só pode ser marcado depois que o bloco estiver lá.
        """
        self.publicar_base("202610", "202611")
        self.preparar_outubro_em_previa()
        self.ajustes.write_text(json.dumps({"flashFechado": {"202610": {"fechado": True, "em": "2026-11-12T14:30:00"}}}),
                                encoding="utf-8")
        self.assertEqual(self.rodar("2026-11-12"), 0)
        selado = self.ler(SNAP)
        self.assertTrue(selado["fechamento_final"])
        selado.pop("missoes")                     # como um arquivo selado antes da etapa 36
        saida.gravar(self.destino / SNAP, selado)
        antes = (self.destino / SNAP).read_bytes()

        self.cons.chamadas.clear()
        self.assertEqual(self.rodar("2026-11-20"), 0)
        self.assertEqual((self.destino / SNAP).read_bytes(), antes, "o mês selado foi reescrito")
        self.assertNotIn("missoes", self.ler(SNAP))
        self.assertEqual(self.consultas_de_cobertura("202610"), [],
                         "o mês selado foi consultado: em_previa não deveria nem listá-lo")
        self.assertTrue(self.consultas_de_cobertura("202611"), "o mês de referência deixou de ser consultado")

    def test_um_mes_em_previa_custa_uma_consulta_da_cobertura(self):
        """Custo da etapa: uma consulta a mais por mês em prévia, por rodada de carga completa."""
        self.publicar_base("202610", "202611")
        self.preparar_outubro_em_previa()
        self.cons.chamadas.clear()
        self.assertEqual(self.rodar("2026-11-20"), 0)
        self.assertEqual(len(self.consultas_de_cobertura("202610")), 1)
        self.assertEqual(len(self.consultas_de_cobertura("202611")), 1)


class TestMesPassado(unittest.TestCase):
    """_missoes(passado=True) e _missoes_da_previa, direto (funções de scripts/gerar.py)."""

    def setUp(self):
        self.log = logging.getLogger("teste.missoes.previa")
        self.pasta = tempfile.TemporaryDirectory()
        self.bases = Path(self.pasta.name)
        (self.bases / "202610.csv").write_text(CSV, encoding="utf-8")
        self.addCleanup(self.pasta.cleanup)

    def dados(self, anomes="202610"):
        clientes = [types.SimpleNamespace(pv=pv, rota=r) for pv, r in ROTA_DO_CLIENTE.items()]
        return types.SimpleNamespace(cal=types.SimpleNamespace(anomes=anomes), clientes=clientes)

    def cons(self, anomes="202610"):
        linhas = [_fato(anomes, rota, pv, produto=prod, cob=1) for pv, prod, rota in COBERTOS[anomes]]
        linhas.append({M.ColMissao.CODIGO: "901", M.ColMissao.NOME: "Missão Alfa",
                       M.ColMissao.ROTA: "R1", M.ColMissao.REALIZADO: 99})
        return ConsultaFalsa({M.OBJ_META: linhas, M.OBJ_MISSOES: linhas[-1:]})

    def chamou_a_fonte_antiga(self, cons) -> bool:
        return any(c[0] == M.OBJ_MISSOES for c in cons.chamadas)

    def test_mes_passado_cruza_o_mes_pedido_e_nao_o_da_rodada(self):
        cons = self.cons("202610")
        doc, avisos = gerar._missoes(cons, self.dados("202612"), {}, None, self.log, self.bases,
                                     anomes="202610", passado=True)
        self.assertEqual(doc["anomes"], "202610")
        self.assertEqual({m["nome"]: m["realizado"] for m in doc["missoes"]},
                         {"Missão Alfa": 1, "Missão Beta": 0})
        self.assertEqual(avisos, [])

    def test_rede_de_seguranca_nao_roda_para_um_mes_passado(self):
        """Ela apura pelo mês corrente: contra um mês passado só produziria divergência falsa."""
        self.assertTrue(gm.COMPARAR_COM_PROGRESSO_TAREFA, "a rede de segurança está desligada: ajuste o teste")
        cons = self.cons("202610")
        doc, _ = gerar._missoes(cons, self.dados(), {}, None, self.log, self.bases, anomes="202610", passado=True)
        self.assertFalse(self.chamou_a_fonte_antiga(cons))
        self.assertNotIn("comparacao", doc)
        # no mês da rodada ela continua rodando, como antes
        cons2 = self.cons("202610")
        doc2, _ = gerar._missoes(cons2, self.dados(), {}, None, self.log, self.bases)
        self.assertTrue(self.chamou_a_fonte_antiga(cons2))
        self.assertIn("comparacao", doc2)

    def test_base_ausente_ou_ilegivel_nao_gera_documento_nenhum(self):
        for anomes in ("209901",):   # mês sem arquivo na pasta
            doc, avisos = gerar._missoes(self.cons(), self.dados(), {}, None, self.log, self.bases,
                                         anomes=anomes, passado=True)
            self.assertIsNone(doc, "um documento parcial foi montado para um mês sem base")
            self.assertEqual(len(avisos), 1)
            self.assertIn("não publicada", avisos[0])
            self.assertIn(anomes, avisos[0])

    def test_base_so_com_cabecalho_nao_gera_documento_nenhum(self):
        (self.bases / "202609.csv").write_text(CABECALHO, encoding="utf-8")
        doc, avisos = gerar._missoes(self.cons(), self.dados(), {}, None, self.log, self.bases,
                                     anomes="202609", passado=True)
        self.assertIsNone(doc)
        self.assertIn("nenhuma linha válida", avisos[0])

    def test_cobertura_vazia_nao_gera_documento_nenhum(self):
        """Zero para todo mundo é pior que a ausência do bloco: a ausência o painel já sabe tratar."""
        cons = ConsultaFalsa({M.OBJ_META: [_fato("202610", "R1", 9001, cob=0)]})
        doc, avisos = gerar._missoes(cons, self.dados(), {}, None, self.log, self.bases,
                                     anomes="202610", passado=True)
        self.assertIsNone(doc)
        self.assertIn("veio vazia", avisos[0])

    def test_cobertura_indisponivel_no_modelo_nao_gera_documento_nenhum(self):
        cons = ConsultaFalsa({M.OBJ_META: [{CM.META_ROTA: "R1", CM.CLIENTE: "9001", CM.COB_REAL: 1}]})
        with self.assertLogs("gerador.fontes", "WARNING"):
            doc, avisos = gerar._missoes(cons, self.dados(), {}, None, self.log, self.bases,
                                         anomes="202610", passado=True)
        self.assertIsNone(doc)
        self.assertIn("indisponível", avisos[0])

    def test_mes_da_rodada_continua_publicando_documento_sem_missoes(self):
        """O mês corrente NÃO muda: base ausente segue dando um documento com a razão (P6)."""
        doc, avisos = gerar._missoes(self.cons(), self.dados("209901"), {}, None, self.log, self.bases)
        self.assertEqual((doc["anomes"], doc["missoes"]), ("209901", []))
        self.assertIn("não publicada", doc["base"]["erro"])
        self.assertTrue(any("não pontua neste mês" in a for a in avisos))

    def test_previa_recusa_um_dicionario_que_nao_e_do_mes_pedido(self):
        """Guarda contra montar o documento de um mês em cima da API de outro."""
        arquivos = {"v1/index.json": {"mes_referencia": {"anomes": "202611", "fechamento": True}}}
        avisos = gerar._missoes_da_previa(arquivos, self.cons(), self.dados(), {}, "202610", self.log, self.bases)
        self.assertNotIn("v1/missoes.json", arquivos)
        self.assertEqual(len(avisos), 1)
        self.assertIn("a consulta veio em 202611", avisos[0])

    def test_previa_poe_o_documento_so_no_dicionario_daquele_mes(self):
        arquivos = {"v1/index.json": {"mes_referencia": {"anomes": "202610", "fechamento": True}}}
        avisos = gerar._missoes_da_previa(arquivos, self.cons(), self.dados(), {}, "202610", self.log, self.bases)
        self.assertEqual(avisos, [])
        self.assertEqual(arquivos["v1/missoes.json"]["anomes"], "202610")
        # é o formato que fechado.missoes_do_mes aceita para aquele mês, e só para ele
        self.assertIsNotNone(fechado.missoes_do_mes(arquivos, "202610"))
        self.assertIsNone(fechado.missoes_do_mes(arquivos, "202611"))

    def test_falha_de_consulta_na_previa_vira_aviso_e_nao_derruba_a_rodada(self):
        arquivos = {"v1/index.json": {"mes_referencia": {"anomes": "202610", "fechamento": True}}}
        with mock.patch.object(fontes, "carregar_cobertura_missoes", side_effect=RuntimeError("timeout")):
            avisos = gerar._missoes_da_previa(arquivos, self.cons(), self.dados(), {}, "202610", self.log, self.bases)
        self.assertNotIn("v1/missoes.json", arquivos)
        self.assertEqual(len(avisos), 1)
        self.assertIn("timeout", avisos[0])
        self.assertIn("o snapshot já tem", avisos[0])


if __name__ == "__main__":
    unittest.main()
