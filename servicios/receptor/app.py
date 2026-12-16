# Autor: Omega
# Fecha: 2026-12-14
# Propósito: Servicio receptor de la tienda, con métricas y apagado ordenado
import json
import os
import signal
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit

PUERTO = int(os.environ.get("PORT", "9000"))


class Receptor(BaseHTTPRequestHandler):
    def responder(self, codigo, cuerpo):
        datos = cuerpo.encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(datos)

    def do_GET(self):
        if self.path == "/salud":
            self.responder(200, "ok")
        else:
            self.responder(404, "no encontrado")

    def do_POST(self):
        url = urlsplit(self.path)
        if url.path != "/alerta":
            self.responder(404, "no encontrado")
            return
        canal = parse_qs(url.query).get("canal", ["sin-canal"])[0]
        largo = int(self.headers.get("Content-Length", 0))
        crudo = self.rfile.read(largo)
        try:
            datos = json.loads(crudo)
        except ValueError:
            self.responder(400, "json invalido")
            return
        print(f"canal={canal} alerta={json.dumps(datos, separators=(',', ':'))}", flush=True)
        self.responder(200, "recibido")


servidor = HTTPServer(("0.0.0.0", PUERTO), Receptor)


def apagar(senal, marco):
	threading.Thread(target=servidor.shutdown).start()


signal.signal(signal.SIGTERM, apagar)
servidor.serve_forever()
servidor.server_close()
print("apagado ordenado", flush=True)
