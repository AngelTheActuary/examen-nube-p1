# Autor: Omega
# Fecha: 2026-12-29
# Propósito: Aquí voy a tener los endpoints de la api

import hmac
import socket

import requests
import yaml
from flask import Blueprint, current_app, jsonify, request

import config
import metricas
from datos import guardar_carga, leer_existencias

rutas = Blueprint("rutas", __name__)

# P1: Revisión de que el yaml tenga la estrictura correcta
def buscar_error(carga):
        if not isinstance(carga, dict) or not isinstance(carga.get("items"), list):
                return "formato inválido"

        for item in carga["items"]:
                if not isinstance(item, dict):
                        return "item inválido"
                if not isinstance(item.get("sku"), str):
                        return "sku inválido"
                cantidad=item.get("cantidad")
                # True también cuenta como int en Python, por eso descarto bool aparte
                if not isinstance(cantidad, int) or isinstance(cantidad, bool) or cantidad < 0:
                        return "cantidad inválida"

        return None

@rutas.route("/existencias/<sku>")
def existencias(sku):
        cantidad=leer_existencias(sku)
        return jsonify({"sku": sku, "cantidad": cantidad})

@rutas.route("/carga", methods=["POST"])
def carga():
        # P4: aquí se usa compare_digest para comprar la llave en tiempo constante
        llave_recibida=request.headers.get("X-Api-Key", "")
        if not hmac.compare_digest(llave_recibida.encode(), config.API_KEY.encode()):
                return "no", 403

        #P1: se ocupa safe_load en lugar de load para que no ejecute código raro del yaml
        try:
                contenido=yaml.safe_load(request.data)
        except yaml.YAMLError:
                return "el yaml es inválido", 400

        # aquí se validan las cosas antes de meterlas a sqlite
        error=buscar_error(contenido)
        if error:
                return error, 400

        guardar_carga(contenido["items"])
        return "ok"

@rutas.route("/diagnostico")
def diagnostico():
        host = request.args.get("host", "catalogo")

        #P2: aqui se dehjan pasar solo los host que esten la lista blanca de config.py
        puerto=config.LISTA_SERVICIOS.get(host)
        if puerto is None:
                return jsonify({"error": "host no permitido"}), 400

        #P2: conexión directa con socket (sin usar ping/subprocess ni shell)
        try:
                with socket.create_connection((host, puerto), timeout=2):
                        pass
        except OSError as error:
                current_app.logger.warning("No se pudo conectar a %s: %s", host, error)
                return jsonify({"servicio": host, "estado": "caído"}), 502

        return jsonify({"servicio": host, "estado": "activo"})

@rutas.route("/precio/<sku>")
def precio(sku):
    try:
        # P7: máximo 2 segundos, y los certificados sí se revisan
        r = requests.get(config.CATALOGO_URL, timeout=2)
        r.raise_for_status()
        productos = r.json()
        metricas.anotar_catalogo(True)
    # P8: solo atrapo los errores esperados y los dejo en la bitácora
    except (requests.RequestException, ValueError) as error:
        metricas.anotar_catalogo(False)
        current_app.logger.warning("catalogo no disponible: %s", error)
        return jsonify({"error": "catalogo no disponible"}), 502
    for p in productos:
        if str(p["id"]) == sku:
            return jsonify(p)
    return jsonify({"error": "sku desconocido"}), 404

# 2.3 endpoint simple para el healthcheck del docker
@rutas.route("/salud")
def salud():
        return "ok"

# 2.5: Prometheus la lee cada 10 segundos
@rutas.route("/metrics")
def metrics():
    return metricas.texto(), 200, {"Content-Type": "text/plain; version=0.0.4"}
