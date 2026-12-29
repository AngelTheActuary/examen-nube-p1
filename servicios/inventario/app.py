# inventario/app.py: código copiado de la pagina 5 del pdf segunda parte del examen en la sección app.py

import os
import sqlite3
# eliminamos import subprocess y lo reemplazo poniendo socket
import socket
#esto va a cerrar la conexión sola aunque la consulta falle
from contextlib import closing

# Añadí esta librería en p4
import hmac # Autenticación y comparaciones

import requests
import yaml
from flask import Flask, jsonify, request

app = Flask(__name__)

# QUité esto en P4 ->  API_KEY = "inv-###############"
# P4: Compose
def leer_llave():
        ruta=os.environ.get("API_KEY_FILE", "/run/secrets/inventario_api_key")
        with open(ruta, encoding="utf-8") as archivo:
                # strip quita espcacios y saltos de línea
                llave = archivo.read().strip()
        # Esto va a checar que no esté vacía
        if not llave:
                raise RuntimeError("El archivo en que se encuyenttra en la API  está vacío")
        return llave

API_KEY = leer_llave()

# En P6 se cambió DB = "inventario.db"
DB = os.environ.get("DB_RUTA", "/datos/inventario.db")
# P7: la dirección del catálogo se lee una sola vez, al arrancar
CATALOGO_URL = os.environ.get("CATALOGO_URL", "http://catalogo:5000")

# LISTA DE LOS servicios internos que /diagnostico tiene permiso de revisar nombre -> puerto
LISTA_SERVICIOS = {
        "catalogo": 5000,
        "web": 8080,
        "receptor": 9000,
}

#Se quitó en P6
# def db():
#    con = sqlite3.connect(DB)
#    con.execute(
#        "CREATE TABLE IF NOT EXISTS existencias "
#        "(sku TEXT, cantidad INTEGER)"
#    )
#    return con

# Creado en P6
def db():
        return sqlite3.connect(DB)

def crear_esquema():
        with closing(db()) as con:
                con.execute(
                        "CREATE TABLE IF NOT EXISTS existencias "
                        "(sku TEXT, cantidad INTEGER)"
                )
                con.commit()

crear_esquema()

#end P6

# BORRÉ ESTO
# @app.route("/existencias/<sku>")
# def existencias(sku):
#    con = db()
#    fila = con.execute(
#        "SELECT cantidad FROM existencias WHERE sku = '" + sku + "'"
#    ).fetchone()
#    return jsonify({"sku": sku, "cantidad": fila[0] if fila else 0})
@app.route("/existencias/<sku>")
def existencias(sku):
    # El ? lo que hace es mander al SKU aparte haciendo que SQLite lo trate como un dato
    with closing(db()) as con:
        fila = con.execute(
            "SELECT cantidad FROM existencias WHERE sku = ?", (sku,)
        ).fetchone()
    return jsonify({"sku": sku, "cantidad": fila[0] if fila else 0})

@app.route("/carga", methods=["POST"])
def carga():
#    if request.headers.get("X-Api-Key") != API_KEY:
#        return "no", 403
#    Quité el cóðigo anterior en P4 e hicé el cambio por API_KEY

#    P4 Esto hara que no se den pistas acerca de la llave
    llave_recibida=request.headers.get("X-Api-Key", "")
    if not hmac.compare_digest(llave_recibida.encode(), API_KEY.encode()):
        return "no", 403

    # Modifiqué la línea datos=yaml.load(request.data, Loader=yaml.Loader), la terminal va a marcaar 10 passed
    # SAFE_LOAD no construye los objetos de python y no ejecuyta el códido del cliente
    try:
        datos=yaml.safe_load(request.data)
    except yaml.YAMLError:
        return "el yaml es inválido", 400
    # Con este cambió va a poder pasar sin_items e items_no_lista, la terminal va a marcar 12 passed
    # va a resisar el diccionario primero porque sino .get fsallaría con otro tipo 
    if not isinstance(datos, dict) or not isinstance(datos.get("items"), list):
        return "formato inválido", 400
    #CXon esto van a poder pasar los casos cantidad_negativa, cantidad_texto y sku_numero que fueron los casos donde escribí el tabulador por que había unos problemas con los espacios
    #Se vaidó antes de abrir la base entonces si hay una carga inbválida no va a guatdar nda
    for item in datos["items"]:
        if not isinstance(item,dict):
                return "item inválido", 400
        if not isinstance(item.get("sku"), str):
                return "sku inválido", 400
        cantidad=item.get("cantidad")
        if (not isinstance(cantidad, int) or isinstance(cantidad, bool) or cantidad < 0):
                return "cantidad inválida", 400
    ##Hasta aquí terminé las modifcaciones que hicé del punto 2.2

#    con = db()
# Se borró esto
#    for item in datos["items"]:
#        con.execute(
#            "INSERT INTO existencias VALUES ('%s', %s)"
#            % (item["sku"], item["cantidad"])
#        )
#    con.commit()
#    return "ok"

        # Los ? mandan los valores a[parte y SQLite nunca los lee como parte del SQL
    with closing(db()) as con:
        for item in datos["items"]:
                con.execute(
                        "INSERT INTO existencias VALUES (?, ?)",
                        (item["sku"], item["cantidad"]),
                )
        con.commit()
    return "ok"

#REEMPLAZE ESTO DE FORMA COMPLETA
#@app.route("/diagnostico")
#def diagnostico():
#    host = request.args.get("host", "catalogo")
#    return subprocess.check_output("ping -c 1 " + host, shell=True)

@app.route("/diagnostico")
def diagnostico():
        # Si no se manda host, se va a revisar el catálogo por defecto
        host=request.args.get("host","catalogo")

        # esto va a buscar conincidencias exactas en la lista
        puerto=LISTA_SERVICIOS.get(host)
        if puerto is None:
                return jsonify({"error": "host no permitido"}), 400

        # Abre conexión TCP directa al puerto no usando shell ni ping, timeout=2 va a evitar que la petición se quede colgada en caso de que el sevicio no responda
        try:
                with socket.create_connection((host, puerto), timeout=2): pass
        except OSError as error:
                # OSError va a atrapar un puerto cerrado, un timeout o un host no encontrado
                app.logger.warning("No se pudo conectar a %s: %s", host, error)
                return jsonify({"servicio": host, "estado": "caído"}), 502
        return jsonify({"servicio":host, "estado":"activo"})

# EN P7 y P8 esto se borró
# @app.route("/precio/<sku>")
# def precio(sku):
#    try:
#        url = os.environ.get("CATALOGO_URL", "http://catalogo:5000")
#        r = requests.get(url, verify=False)
#        for p in r.json():
#            if str(p["id"]) == sku:
#                return jsonify(p)
#    except:
#        pass
#    return jsonify({})

@app.route("/precio/<sku>")
def precio(sku):
    try:
        # P7: máximo 2 segundos, y los certificados se revisan otra vez
        r = requests.get(CATALOGO_URL, timeout=2)
        r.raise_for_status()
        productos = r.json()
    # P8: solo atrapo los errores esperados y los dejo en la bitácora
    except (requests.RequestException, ValueError) as error:
        app.logger.warning("catalogo no disponible: %s", error)
        return jsonify({"error": "catalogo no disponible"}), 502
    for p in productos:
        if str(p["id"]) == sku:
            return jsonify(p)
    return jsonify({"error": "sku desconocido"}), 404

# 2.3, esto consulta el HEALTHCHECK y esto es para saber siu el servicio puede responder
@app.route("/salud")
def salud():
        return "ok"
