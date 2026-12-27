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
    datos = yaml.load(request.data, Loader=yaml.Loader)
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
