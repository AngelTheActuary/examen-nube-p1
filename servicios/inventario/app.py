# Autor: Omega
# Fecha: 2026-12-29
# Propósito: Punto de entrada: arma el servicio para gunicorn (app:app)

from flask import Flask

from datos import crear_esquema
from rutas import rutas

app = Flask(__name__)
app.register_blueprint(rutas)

# Se ejecuta una sola vez, al arrancar
crear_esquema()
