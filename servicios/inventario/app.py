# inventario/app.py: código copiado de la pagina 5 del pdf segunda parte del examen en la sección app.py
import os
import sqlite3
import subprocess

import requests
import yaml
from flask import Flask, jsonify, request

app = Flask(__name__)
API_KEY = "inv-9f2c7a1e-PRODUCCION"
DB = "inventario.db"


def db():
    con = sqlite3.connect(DB)
    con.execute(
        "CREATE TABLE IF NOT EXISTS existencias "
        "(sku TEXT, cantidad INTEGER)"
    )
    return con


@app.route("/existencias/<sku>")
def existencias(sku):
    con = db()
    fila = con.execute(
        "SELECT cantidad FROM existencias WHERE sku = '" + sku + "'"
    ).fetchone()
    return jsonify({"sku": sku, "cantidad": fila[0] if fila else 0})


@app.route("/carga", methods=["POST"])
def carga():
    if request.headers.get("X-Api-Key") != API_KEY:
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

    con = db()
    for item in datos["items"]:
        con.execute(
            "INSERT INTO existencias VALUES ('%s', %s)"
            % (item["sku"], item["cantidad"])
        )
    con.commit()
    return "ok"


@app.route("/diagnostico")
def diagnostico():
    host = request.args.get("host", "catalogo")
    return subprocess.check_output("ping -c 1 " + host, shell=True)


@app.route("/precio/<sku>")
def precio(sku):
    try:
        url = os.environ.get("CATALOGO_URL", "http://catalogo:5000")
        r = requests.get(url, verify=False)
        for p in r.json():
            if str(p["id"]) == sku:
                return jsonify(p)
    except:
        pass
    return jsonify({})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=7000, debug=True)
