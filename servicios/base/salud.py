# Autor: Omega
# Fecha: 2026-12-30
# Propósito: Preguntar a /salud; si algo falla, termina con código 1
import os
import urllib.request

puerto = os.environ["PORT"]
urllib.request.urlopen(f"http://127.0.0.1:{puerto}/salud", timeout=2)
