# Autor: Omega
# Fecha: 2026-12-29
# Propósito: Aquí ingresé lo de sqlite y poder separarlo de las rutas de con Flask

import sqlite3
from contextlib import closing

import config

# Esta función abre la conexión a la base de datos usando la ruta de config
def db():
        return sqlite3.connect(config.DB_RUTA)

# Crear la tabla de existencia (se corre al arrancar)
def crear_esquema():
        with closing(db()) as con:
                con.execute("CREATE TABLE IF NOT EXISTS existencias (sku TEXT, cantidad INTEGER)")
                con.commit()

# Esta función busca cuántas puiezas hay de un sku y si no sale regresa 0
def leer_existencias(sku):
        with closing(db()) as con:
                fila=con.execute("SELECT cantidad FROM existencias WHERE sku = ?", (sku,)).fetchone()
        if fila:
                return fila[0]
        return 0

# Aquí se meten todos los items y hasta el final hace commit en caso de que uno falle
def guardar_carga(items):
        with closing (db()) as con:
                for item in items:
                        con.execute(
                                "INSERT INTO existencias VALUES (?,?)",
                                (item["sku"], item["cantidad"]),
                        )
                con.commit()

