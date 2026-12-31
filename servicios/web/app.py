# Autor: Omega
# Fecha: 2026-12-14
# Propósito: Servicio web de la tienda, con métricas y apagado ordenado
import json
import math
import os
import signal
import threading
# Agregué estas dois libreías en 4.1
import time
###

from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import urlopen

PUERTO=int(os.environ.get("PORT","8080"))
CATALOGO = os.environ.get("CATALOGO_URL", "http://catalogo:5000")
SOLICITUDES={}
DEPENDENCIA_ARRIBA = float("nan")

def contar(codigo):
	SOLICITUDES[codigo]=SOLICITUDES.get(codigo,0) + 1

###### ESTO LOA GREGUÉ EN 4.1

# límites del histograma en segundos
LIMITES = (0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5)

# Aquí pusé los diccionarios para guardar el conteo de cada cubeta
CUBETAS = {str(limite): 0 for limite in LIMITES}
CUBETAS["+Inf"] = 0

# Para el tiempo y las solicitudes
DURACION_SUMA = 0.0
DURACION_TOTAL = 0

# Candado para evitar problemas cuando lleguen varias peticiones al mismo tiempo
_lock_histograma = threading.Lock()


def validar_segundos(segundos):
    """Validación de n umero en tiempo"""
    if isinstance(segundos, bool) or not isinstance(segundos, (int, float)):
        raise TypeError("La duración debe ser un número (int o float).")
    valor = float(segundos)

    # Evitar que un NaN o infinito rompa las métricas de Prometheus
    if math.isnan(valor) or math.isinf(valor):
        raise ValueError("La duración no puede ser NaN ni infinito.")

    # Aquí valido las duraciones
    if valor < 0:
        raise ValueError("La duración no puede ser negativa.")

    return valor


def obtener_llave_cubeta(segundos):
    """Busca en qué rango cae el tiempo"""
    for limite in LIMITES:
        if segundos <= limite:
            return str(limite)
    # Si fue mayor que todos los límites, cae en +Inf
    return "+Inf"


def observar(segundos):
    """Este va a registrar la duración de una solicitud en el histograma."""
    global DURACION_SUMA, DURACION_TOTAL

    valor = validar_segundos(segundos)
    llave = obtener_llave_cubeta(valor)
    with _lock_histograma:
        CUBETAS[llave] += 1
        DURACION_SUMA += valor
        DURACION_TOTAL += 1


def histograma():
    lineas = [
        "# HELP tienda_duracion_segundos Duración de las solicitudes en segundos.",
        "# TYPE tienda_duracion_segundos histogram",
    ]

    # Sacamos una copia rápida bajo el lock para no leer datos a medias
    with _lock_histograma:
        conteos = [CUBETAS[str(limite)] for limite in LIMITES]
        conteo_inf = CUBETAS["+Inf"]
        suma_actual = DURACION_SUMA
        total_actual = DURACION_TOTAL
        
    acumulado = 0
    for limite, cantidad in zip(LIMITES, conteos):
        acumulado += cantidad
        lineas.append(f'tienda_duracion_segundos_bucket{{le="{limite}"}} {acumulado}')

    # +Inf debe coincidir con el total de observaciones
    acumulado += conteo_inf
    lineas.append(f'tienda_duracion_segundos_bucket{{le="+Inf"}} {acumulado}')

    # SUMA TOTAL
    lineas.append(f"tienda_duracion_segundos_sum {suma_actual:.6f}")
    lineas.append(f"tienda_duracion_segundos_count {total_actual}")

    return lineas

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
	#4.1 antes de return
	lineas += histograma()
	######
	return "\n".join(lineas) + "\n"

class Web(BaseHTTPRequestHandler):
	def responder(self, codigo, cuerpo, tipo="text/plain; charset=utf-8"):
		datos=cuerpo.encode()
		self.send_response(codigo)
		self.send_header("Content-Type", tipo)
		self.end_headers()
		self.wfile.write(datos)

	# Agregué esto e, 4.1
	def do_GET(self):
		inicio=time.perf_counter()
		try:
			self.atender()
		finally:
			if self.path not in ("/salud", "/metrics"):
				observar(time.perf_counter()-inicio)
	#####

	# Cambié do_GET(self) por atender(self)
	def atender(self):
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
