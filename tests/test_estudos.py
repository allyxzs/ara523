import json
import os
import sys
import threading
import unittest
import urllib.request
from datetime import date
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from estudos import core, server  # noqa: E402

RAIZ = os.path.join(os.path.dirname(__file__), "..")
HOJE = date(2026, 12, 15)


class TestSM2(unittest.TestCase):
    def test_primeira_revisao_intervalo_1(self):
        c = core.novo_cartao("2+2?", "4", "Matemática", HOJE)
        r = core.revisar(c, 4, HOJE)
        self.assertEqual(r["intervalo_dias"], 1)
        self.assertEqual(r["vencimento"], "2026-12-16")
        self.assertEqual(r["repeticoes"], 1)

    def test_segunda_revisao_intervalo_6(self):
        c = core.novo_cartao("2+2?", "4", "Matemática", HOJE)
        r = core.revisar(core.revisar(c, 5, HOJE), 5, HOJE)
        self.assertEqual(r["intervalo_dias"], 6)
        self.assertAlmostEqual(r["facilidade"], 2.7)

    def test_terceira_usa_facilidade(self):
        c = {"frente": "x", "verso": "y", "tema": "t", "facilidade": 2.6,
             "intervalo_dias": 16, "repeticoes": 3,
             "vencimento": "2026-12-13", "revisoes": 3}
        r = core.revisar(c, 5, HOJE)
        self.assertEqual(r["intervalo_dias"], 42)  # round(16 × 2,6)
        self.assertEqual(r["vencimento"], "2027-01-26")

    def test_nota_baixa_reinicia(self):
        c = {"frente": "x", "verso": "y", "tema": "t", "facilidade": 2.36,
             "intervalo_dias": 15, "repeticoes": 3,
             "vencimento": "2026-12-15", "revisoes": 5}
        r = core.revisar(c, 2, HOJE)
        self.assertEqual((r["intervalo_dias"], r["repeticoes"]), (1, 0))
        self.assertAlmostEqual(r["facilidade"], 2.04)

    def test_facilidade_nunca_abaixo_de_1_3(self):
        c = core.novo_cartao("x", "y", "t", HOJE)
        for _ in range(10):
            c = core.revisar(c, 0, HOJE)
        self.assertEqual(c["facilidade"], 1.3)

    def test_nota_invalida(self):
        c = core.novo_cartao("x", "y", "t", HOJE)
        for nota in (-1, 6, 2.5, "4", True):
            with self.assertRaises(core.ErroEstudos):
                core.revisar(c, nota, HOJE)

    def test_nao_muta_original(self):
        c = core.novo_cartao("x", "y", "t", HOJE)
        core.revisar(c, 5, HOJE)
        self.assertEqual(c["repeticoes"], 0)


class TestFilaECarga(unittest.TestCase):
    def setUp(self):
        self.cartoes = core.dados_demo()["cartoes"]

    def test_fila_ordenada_por_atraso(self):
        fila = core.fila_do_dia(self.cartoes, HOJE)
        self.assertEqual(len(fila), 6)
        self.assertEqual(fila[0]["frente"], "Capital da Austrália?")
        self.assertEqual(fila[1]["vencimento"], "2026-12-14")

    def test_carga_14_dias(self):
        carga = core.carga_proximos_dias(self.cartoes, HOJE)
        self.assertEqual(len(carga), 14)
        self.assertEqual(carga[0], {"data": "2026-12-15", "cartoes": 6})
        self.assertEqual(carga[1]["cartoes"], 1)

    def test_retencao_no_vencimento_e_90(self):
        c = [x for x in self.cartoes if x["vencimento"] == "2026-12-15"
             and x["intervalo_dias"] > 0][0]
        self.assertEqual(core.retencao_estimada(c, HOJE), 0.9)

    def test_resumo(self):
        r = core.resumo_cartoes(self.cartoes, HOJE)
        self.assertEqual((r["total"], r["vencidos_hoje"], r["novos"]),
                         (12, 6, 2))


class TestTrilhaEPratica(unittest.TestCase):
    def test_trilha_demo(self):
        t = core.analisar_trilha(core.dados_demo()["trilha"], 45, HOJE)
        self.assertEqual(t["progresso_pct"], 42.9)
        self.assertEqual(t["minutos_restantes"], 480)
        self.assertEqual(t["dias_para_concluir"], 11)
        self.assertEqual(t["data_prevista"], "2026-12-26")

    def test_trilha_concluida(self):
        t = core.analisar_trilha(
            [{"nome": "a", "minutos": 30, "feito": True}], 45, HOJE)
        self.assertEqual((t["dias_para_concluir"], t["proximo_modulo"]),
                         (0, None))

    def test_ritmo_invalido(self):
        with self.assertRaises(core.ErroEstudos):
            core.analisar_trilha(core.dados_demo()["trilha"], 0, HOJE)

    def test_pratica_demo(self):
        d = core.dados_demo()
        p = core.corrigir_pratica(d["questoes"], d["respostas"])
        self.assertEqual((p["acertos"], p["pct"]), (5, 62.5))
        self.assertEqual(p["temas_fracos"],
                         ["Geografia", "Matemática", "Química"])

    def test_pratica_erros(self):
        d = core.dados_demo()
        with self.assertRaises(core.ErroEstudos):
            core.corrigir_pratica(d["questoes"], [0])
        with self.assertRaises(core.ErroEstudos):
            core.corrigir_pratica(d["questoes"], [9] * 8)


class TestDemoExemploGrafico(unittest.TestCase):
    def test_demo_deterministica(self):
        self.assertEqual(core.demo(), core.demo())
        self.assertEqual(core.demo()["hoje"], "2026-12-15")

    def test_exemplos_espelham_demo(self):
        d = core.dados_demo()
        cartoes = core.carregar_json(os.path.join(RAIZ, "exemplo/cartoes.json"))
        trilha = core.carregar_json(os.path.join(RAIZ, "exemplo/trilha.json"))
        pratica = core.carregar_json(os.path.join(RAIZ, "exemplo/pratica.json"))
        self.assertEqual(cartoes, d["cartoes"])
        self.assertEqual(trilha, d["trilha"])
        self.assertEqual(pratica["questoes"], d["questoes"])

    def test_grafico_deterministico_e_igual_ao_asset(self):
        svg = core.grafico_svg()
        self.assertEqual(svg, core.grafico_svg())
        with open(os.path.join(RAIZ, "assets/grafico.svg"),
                  encoding="utf-8") as f:
            self.assertEqual(svg, f.read())


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0),
                                           server.fazer_handler())
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, rota):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{rota}", timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def _post(self, rota, obj):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}{rota}",
            data=json.dumps(obj).encode(), method="POST",
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as r:
            return json.loads(r.read())

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(corpo)["ok"])

    def test_pagina_e_fichario(self):
        status, corpo = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("Fichário de Revisão", corpo)

    def test_api_demo_e_revisar(self):
        _, corpo = self._get("/api/demo")
        demo = json.loads(corpo)
        self.assertEqual(len(demo["fila_completa"]), 6)
        r = self._post("/api/revisar", {"cartao": demo["fila_completa"][0],
                                       "nota": 5, "hoje": "2026-12-15"})
        self.assertEqual(r["intervalo_dias"], 42)

    def test_api_trilha(self):
        t = self._post("/api/trilha", {"ritmo_min_dia": 90})
        self.assertEqual(t["dias_para_concluir"], 6)  # ceil(480/90)


if __name__ == "__main__":
    unittest.main()
