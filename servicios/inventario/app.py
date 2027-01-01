# Autor: Omega
# Fecha: 2026-12-29
# Propósito: Punto de entrada: arma el servicio para gunicorn (app:app)

from flask import Flask

import metricas
from datos import crear_esquema
from rutas import rutas

app = Flask(__name__)
app.register_blueprint(rutas)
app.before_request(metricas.iniciar)
app.after_request(metricas.contar)

# Se ejecuta una sola vez, al arrancar
crear_esquema()
