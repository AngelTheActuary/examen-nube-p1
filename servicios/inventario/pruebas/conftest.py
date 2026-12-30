# Autor: Omega
# Fecha: 2026-12-28
# Propósito: Configurar el cliente de pruebas, la base temporal y bloquear la red

# Añadí estas librerías en P4
import os
import tempfile
from pathlib import Path

#  P4 - creo una llave para las pruebas
archivo_llave = Path(tempfile.mkdtemp()) / "llave"
archivo_llave.write_text("llave-de-prueba\n")
os.environ["API_KEY_FILE"]=str(archivo_llave)
# AGREGADO en P6
os.environ["DB_RUTA"] = str(archivo_llave.parent / "arranque.db")


# Librería para escribir y ejecutar pruebas automáticas
import pytest

# Librería para hacer peticiones HTTP hacia un catálogo
import requests

#aquí voy a importar el archivo app.py
import config
import datos as almacen
import app as inventario

# @pytest.fixture convierte la función en una preparación reutilizable
# autouse=True: hará que se ejecute en todas las pruebas
# monkeypatch: reemplaza un objeto o una función y luego lo restaura
@pytest.fixture(autouse=True)
def bloquear_red(monkeypatch):
        # *args y **kwargs aceptan cualquier argumento
        def simular_red_caida(*args, **kwargs):
                raise requests.ConnectionError("La red está deshabilitada en pruebas")
        monkeypatch.setattr(requests, "get", simular_red_caida)


# Crea un cliente de pruebas de Flask con una base de datos temporal,
# para que cada prueba empiece limpia y no toque datos reales
@pytest.fixture
def cliente(tmp_path, monkeypatch):
    ruta_db_temporal = tmp_path / "prueba.db"
    monkeypatch.setattr(config, "DB_RUTA", str(ruta_db_temporal))

    # P6 función inviocada en p6
    almacen.crear_esquema()

    return inventario.app.test_client()
