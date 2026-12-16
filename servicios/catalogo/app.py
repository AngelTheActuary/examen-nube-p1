# Autor: Omega
# Fecha: 2026-12-14
# Propósito: Servicio catalogo de la tienda, con métricas y apagado ordenado
import json
import os
import signal
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

PUERTO=int(os.environ.get("PORT","5000"))
PRODUCTOS = [
	{"id": 1, "nombre": "Cuaderno", "precio":45},
	{"id": 2, "nombre": "Pluma", "precio":12},
]
SOLICITUDES={}

def contar(codigo):
	SOLICITUDES[codigo]=SOLICITUDES.get(codigo,0)+1

def metricas():
	lineas=[
		"# HELP tienda_solicitudes_total Solicitudes respondidas por código HTTP.",
		"# TYPE tienda_solicitudes_total counter",
	]
	for codigo, n in sorted(SOLICITUDES.items()):
		lineas.append(f'tienda_solicitudes_total{{codigo="{codigo}"}} {n}')
	return "\n".join(lineas) + "\n"

class Catalogo(BaseHTTPRequestHandler):
	def responder(self, codigo, cuerpo, tipo="text/plain; charset=utf-8"):
		datos=cuerpo.encode()
		self.send_response(codigo)
		self.send_header("Content-Type", tipo)
		self.end_headers()
		self.wfile.write(datos)

	def do_GET(self):
		if self.path == "/salud":
			self.responder(200,"ok")
		elif self.path == "/metrics":
			self.responder(200,metricas(),"text/plain;version=0.0.4")
		elif self.path == "/":
			contar(200)
			self.responder(200,json.dumps(PRODUCTOS), "application/json")
		else:
			contar(404)
			self.responder(404, "no encontrado")

servidor = HTTPServer(("0.0.0.0", PUERTO), Catalogo)


def apagar(senal, marco):
	threading.Thread(target=servidor.shutdown).start()


signal.signal(signal.SIGTERM, apagar)
servidor.serve_forever()
servidor.server_close()
print("apagado ordenado", flush=True)
