import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from atalhos_globais import core  # noqa: E402
from atalhos_globais.cli import main as cli_main  # noqa: E402
from atalhos_globais.server import fazer_handler  # noqa: E402


class TestNormalizacao(unittest.TestCase):
    def test_ordem_e_caixa(self):
        self.assertEqual(core.normalizar_combinacao("Shift+Ctrl+K"),
                         "ctrl+shift+k")

    def test_aliases(self):
        self.assertEqual(core.normalizar_combinacao("Control+Option+T"),
                         "ctrl+alt+t")
        self.assertEqual(core.normalizar_combinacao("cmd+shift+s"),
                         "shift+meta+s")
        self.assertEqual(core.normalizar_combinacao("alt+espaço"), "alt+space")

    def test_sequencia_de_acordes(self):
        self.assertEqual(core.normalizar_combinacao("ctrl+k > ctrl+s"),
                         "ctrl+k ctrl+s")

    def test_erros(self):
        for ruim in ("", "ctrl+shift", "ctrl+ctrl+k", "ctrl+k+j",
                     "ctrl+banana"):
            with self.assertRaises(core.ErroAtalho, msg=ruim):
                core.normalizar_combinacao(ruim)


class TestConflitos(unittest.TestCase):
    def test_demo_tres_conflitos(self):
        d = core.demo()
        self.assertEqual(d["total_atalhos"], 10)
        self.assertEqual(d["total_conflitos"], 3)
        tipos = {c["tipo"] for c in d["conflitos"]}
        self.assertEqual(tipos, {"duplicado", "entre_apps", "sombra_prefixo"})

    def test_entre_apps_eh_ctrl_shift_k(self):
        d = core.demo()
        entre = [c for c in d["conflitos"] if c["tipo"] == "entre_apps"][0]
        self.assertEqual(entre["combinacao"], "ctrl+shift+k")
        self.assertEqual({e["app"] for e in entre["envolvidos"]},
                         {"Editor", "Terminal"})

    def test_sombra_de_prefixo(self):
        d = core.demo()
        sombra = [c for c in d["conflitos"]
                  if c["tipo"] == "sombra_prefixo"][0]
        self.assertEqual(sombra["combinacao"], "ctrl+k")
        self.assertIn("ctrl+k ctrl+s", sombra["detalhe"])

    def test_perfis_isolados_nao_conflitam(self):
        # ctrl+shift+k também existe no perfil jogo: não gera conflito extra.
        d = core.demo()
        self.assertTrue(all(c["perfil"] == "trabalho"
                            for c in d["conflitos"]))

    def test_config_invalida(self):
        with self.assertRaises(core.ErroAtalho):
            core.analisar({"atalhos": []})
        with self.assertRaises(core.ErroAtalho):
            core.analisar({"outra": 1})


class TestSugestoes(unittest.TestCase):
    def test_sugestoes_livres_e_proximas(self):
        ocupadas = {"ctrl+shift+k", "ctrl+k", "ctrl+k ctrl+s",
                    "ctrl+alt+t", "alt+tab"}
        sugestoes = core.sugerir("ctrl+shift+k", ocupadas)
        self.assertEqual(sugestoes[:2], ["ctrl+shift+j", "ctrl+shift+l"])
        for s in sugestoes:
            self.assertNotIn(s, ocupadas)

    def test_sugestao_nao_faz_sombra(self):
        ocupadas = {"ctrl+k ctrl+s"}
        for s in core.sugerir("ctrl+k", ocupadas):
            self.assertNotEqual(s, "ctrl+k")

    def test_conflitos_trazem_sugestoes(self):
        for c in core.demo()["conflitos"]:
            self.assertTrue(c["sugestoes"])


class TestExportacao(unittest.TestCase):
    def test_json_normalizado_e_reimportavel(self):
        texto = core.exportar_json(core.CONFIG_DEMO)
        dados = json.loads(texto)
        self.assertEqual(dados["agente"], "ara686")
        combos = [a["combinacao"] for a in dados["atalhos"]]
        self.assertIn("ctrl+shift+k", combos)
        self.assertEqual(core.analisar(dados)["total_atalhos"], 10)

    def test_texto_folha_de_cola(self):
        texto = core.exportar_texto(core.CONFIG_DEMO)
        self.assertIn("== Perfil: trabalho ==", texto)
        self.assertIn("[Editor]", texto)
        self.assertIn("nenhum teclado real é capturado", texto)


class TestDemoGraficoCli(unittest.TestCase):
    def test_demo_deterministica(self):
        self.assertEqual(core.demo(), core.demo())
        self.assertEqual(core.demo()["data_referencia"], "2026-12-15")

    def test_grafico_deterministico(self):
        svg = core.grafico_svg()
        self.assertEqual(svg, core.grafico_svg())
        self.assertIn("mapa de calor", svg)
        self.assertIn("#c0392b", svg)  # aro de conflito

    def test_cli_version_e_demo(self):
        self.assertEqual(cli_main(["--version"]), 0)
        self.assertEqual(cli_main(["demo"]), 0)
        self.assertEqual(cli_main(["comando-que-nao-existe"]), 2)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), fazer_handler())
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

    def _post(self, rota, corpo):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}{rota}",
            data=json.dumps(corpo).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read().decode("utf-8"))

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara686", "porta": 6860})

    def test_pagina_teclado(self):
        status, corpo = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("ARA 686", corpo)
        self.assertIn("Não captura teclado de verdade", corpo)
        self.assertIn("tecla", corpo)

    def test_demo_e_analisar(self):
        status, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["total_conflitos"], 3)
        status, resultado = self._post("/api/analisar", core.CONFIG_DEMO)
        self.assertEqual(status, 200)
        self.assertEqual(resultado["total_atalhos"], 10)

    def test_sugerir_e_exportar(self):
        status, r = self._post("/api/sugerir", {
            "combinacao": "ctrl+shift+k", "perfil": "trabalho",
            "config": core.CONFIG_DEMO})
        self.assertEqual(r["sugestoes"][0], "ctrl+shift+j")
        status, r = self._post("/api/exportar", {
            "formato": "texto", "config": core.CONFIG_DEMO})
        self.assertIn("folha de cola", r["conteudo"])


if __name__ == "__main__":
    unittest.main()
