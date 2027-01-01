# Autor: Omega
# Fecha: 2026-12-29
# Propósito: Configuración básica de gunicorn (este se ocupa para correr inventario en producción)

import json

# dirección y puerto (0.0.0.0 esto va hacer que otros contenedores lo puedan ver)
bind = "0.0.0.0:7000"

# ESTO SE PONDE así porque se pide en el examen
workers=2
# hecho en p6
# carga app.py una sola vez antes de que se creen los porcesos para no ctreat la tabla dos veces
preload_app = True
# end p6
timeout=30
graceful_timeout=10

#logs a stdout para que docker los capture directo
accesslog= "-"

formato_log = {
        "fecha": "%(t)s",
        "metodo": "%(m)s",
        "ruta": "%(U)s",
        "codigo": "%(s)s",
        "segundos": "%(L)s",
}
access_log_format = json.dumps(formato_log)
