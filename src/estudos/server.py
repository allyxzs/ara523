"""Servidor local do ARA 523 — só 127.0.0.1, só stdlib."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import PAGINA

PORTA = 5230


def _demo_completa():
    d = core.dados_demo()
    fila = core.fila_do_dia(d["cartoes"])
    saida = core.demo()
    saida["cartoes"] = d["cartoes"]
    saida["fila_completa"] = [
        dict(c, retencao_estimada=core.retencao_estimada(c)) for c in fila]
    return saida


def fazer_handler():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def _json(self, codigo, obj):
            self._enviar(codigo, json.dumps(obj, ensure_ascii=False))

        def do_GET(self):
            try:
                if self.path == "/":
                    self._enviar(200, PAGINA, "text/html; charset=utf-8")
                elif self.path == "/api/health":
                    self._json(200, {"ok": True, "agente": "ARA 523 Estudos",
                                     "versao": core.VERSAO})
                elif self.path == "/api/demo":
                    self._json(200, _demo_completa())
                elif self.path == "/api/fila":
                    d = core.dados_demo()
                    self._json(200, {"hoje": core.HOJE_DEMO.isoformat(),
                                     "fila": core.fila_do_dia(d["cartoes"])})
                else:
                    self._json(404, {"erro": "rota não encontrada"})
            except core.ErroEstudos as e:
                self._json(400, {"erro": str(e)})

        def do_POST(self):
            try:
                tamanho = int(self.headers.get("Content-Length") or 0)
                if tamanho > 1_000_000:
                    raise core.ErroEstudos("corpo grande demais")
                corpo = json.loads(self.rfile.read(tamanho) or b"{}")
                if self.path == "/api/revisar":
                    cartao = corpo["cartao"]
                    hoje = corpo.get("hoje") or core.HOJE_DEMO.isoformat()
                    self._json(200, core.revisar(cartao, int(corpo["nota"]), hoje))
                elif self.path == "/api/trilha":
                    d = core.dados_demo()
                    modulos = corpo.get("modulos") or d["trilha"]
                    ritmo = int(corpo.get("ritmo_min_dia") or 45)
                    self._json(200, core.analisar_trilha(modulos, ritmo))
                elif self.path == "/api/pratica":
                    d = core.dados_demo()
                    self._json(200, core.corrigir_pratica(
                        corpo.get("questoes") or d["questoes"],
                        corpo.get("respostas") or d["respostas"]))
                else:
                    self._json(404, {"erro": "rota não encontrada"})
            except (core.ErroEstudos, KeyError, TypeError, ValueError) as e:
                self._json(400, {"erro": str(e)})

    return Handler


def servir(porta=PORTA):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), fazer_handler())
    print(f"ARA 523 Estudos em http://127.0.0.1:{porta} (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
