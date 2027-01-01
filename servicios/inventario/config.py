# Autor: Omega
# Fecha: 2026-12-29
# Propósito: se junta todo config para que falle rápido al arrancar si falta algo

import os

# Aqui lee una variable de entorno y en caso de que no esté o esté vacía va a tronar y decir cuál fue
def get_env_obligatoria(nombre):
        valor=os.environ.get(nombre, "").strip()
        if not valor:
                raise RuntimeError(f"Falta la variable obligatoria: {nombre}")
        return valor

# Se saca la ruta desde API_KEY_FILE  y se lle la llave adentro del archivo 
def leer_llave():
        ruta=get_env_obligatoria("API_KEY_FILE")
        with open(ruta, encoding="utf-8") as f:
                llave = f.read().strip() # quté espacios y saltos de línea
        if not llave:
                raise RuntimeError(f"El archivo de la llave está vacío: {ruta}")
        return llave

API_KEY=leer_llave()
DB_RUTA=get_env_obligatoria("DB_RUTA")

CATALOGO_URL=os.environ.get("CATALOGO_URL", "http://catalogo:5000")

# nombre -> puerto
LISTA_SERVICIOS = {
        "catalogo": 5000,
        "web": 8080,
        "enrutador": 9000,
} 
