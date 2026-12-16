# Autor: Omega
# Fecha: 2026-12-14
# Propósito: Servicio web de la tienda, con métricas y apagado ordenado
import json
import os
import signal
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import urlopen

PUERTO=int(os.environ.get("PORT","8080"))
CATALOGO = os.environ.get("CATALOGO_URL", "http://catalogo:5000")
SOLICITUDES={}
DEPENDENCIA_ARRIBA = float("nan")

def contar(codigo):
	SOLICITUDES[codigo]=SOLICITUDES.get(codigo,0) + 1

def metricas():
	lineas=[
		"# HELP tienda_solicitudes_total Solicitudes respondidas por código HTTP.",
		"# TYPE tienda_solicitudes_total counter",
	]
	for codigo, n in sorted(SOLICITUDES.items()):
		lineas.append(f'tienda_solicitudes_total{{codigo="{codigo}"}} {n}')
	lineas += [
		"# HELP tienda_dependencia_arriba 1 si la ultima consulta al catalógo funcionó",
		"# TYPE tienda_dependencia_arriba gauge",
		f"tienda_dependencia_arriba {DEPENDENCIA_ARRIBA}",
	]
	return "\n".join(lineas) + "\n"

class Web(BaseHTTPRequestHandler):
	def responder(self, codigo, cuerpo, tipo="text/plain; charset=utf-8"):
		datos=cuerpo.encode()
		self.send_response(codigo)
		self.send_header("Content-Type", tipo)
		self.end_headers()
		self.wfile.write(datos)

	def do_GET(self):
		global DEPENDENCIA_ARRIBA
		if self.path == "/salud":
			self.responder(200,"ok")
		elif self.path == "/metrics":
			self.responder(200,metricas(),"text/plain;version=0.0.4")
		elif self.path == "/":
			try:
				with urlopen(CATALOGO, timeout=2) as r:
					productos=json.load(r)
				DEPENDENCIA_ARRIBA = 1
			except Exception:
				DEPENDENCIA_ARRIBA = 0
				contar(502)
				self.responder(502, "catalogo no disponible")
				return
			filas="".join(f"<li>{p['nombre']}: ${p['precio']}</li>" for p in productos)
			contar(200)
			self.responder(200, f"<h1>Tienda</h1><ul>{filas}</ul>","text/html; charset=utf-8")
		else:
			contar(404)
			self.responder(404, "no encontrado")

servidor = HTTPServer(("0.0.0.0", PUERTO), Web)


def apagar(senal, marco):
	threading.Thread(target=servidor.shutdown).start()


signal.signal(signal.SIGTERM, apagar)
servidor.serve_forever()
servidor.server_close()
print("apagado ordenado", flush=True)
