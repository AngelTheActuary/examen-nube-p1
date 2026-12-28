# Autor: Omega
# Fecha: 2026-12-28
# Propósito: Pruebas de caracterización para fijar la función de inventario

import app as inventario

CARGA_EJEMPLO = "items:\n  - sku: A1\n    cantidad: 5\n"

# Esta es como una clase false que va a imitar algunas cosas que se usan en app.py
class RespuestaFalsa:
        def json(self):
                return [{"id": 1, "nombre": "batarang", "precio": 50}]

# Aquí se van a hacer comprobaciones cuando se consulta /existencias para un SKU uqe no está en la base.
# El parámetro de "cliente" se definió en la fixture en conftest.py
def test_existencias_sku_inexistente(cliente):
        # Simulamos una petición HTTP GET
        respuesta = cliente.get("/existencias/no-existe")
        # Aqúi convertimos el cuerpo JSON de la repsuesta en un diccionario de Python
        datos = respuesta.get_json()

        assert respuesta.status_code == 200
        assert datos == {"sku": "no-existe", "cantidad": 0}

# Aqui se va a comprobar que /carga va arechar la petición que se haga cuando el cliente no mande el header X-Api-Key
def test_carga_sin_llave(cliente):
        # Simularemos una peticionb HTTP POST envando el YAML en el cuerpo indicando el tipo de contenifdp
        respuesta = cliente.post(
                "/carga",
                data=CARGA_EJEMPLO,
                content_type="application/yaml",
        )

        # Responderá 403 Forbidden y el cuerpo en bytes b"no"
        assert respuesta.status_code == 403
        assert respuesta.data == b"no"

# Se va a comporbar que /carga rechace la petición si la llave X-Api-Key es incorrecta
def test_carga_con_llave_incorrecta(cliente):
        respuesta = cliente.post(
                "/carga",
                data=CARGA_EJEMPLO,
                headers={"X-Api-Key": "llave-falsa"},
                content_type="application/yaml",
        )

        assert respuesta.status_code == 403
        assert respuesta.data == b"no"

# Comprobvación de que /carga acepte la llave válida guardando la información en SQLite
def test_carga_correcta(cliente):
        # Usamos inventario.API_KEY la varaiable de la llave en las pruebas
        respuesta = cliente.post(
                "/carga",
                data=CARGA_EJEMPLO,
                headers={"X-Api-Key": inventario.API_KEY},
                content_type="application/yaml",
        )

        assert respuesta.status_code == 200
        assert respuesta.data == b"ok"

        # Se va a hacer un GET en la misma base temporal para confirmar que el INSERT realmente ocurrió
        consulta = cliente.get("/existencias/A1")
        assert consulta.status_code == 200
        assert consulta.get_json() == {"sku": "A1", "cantidad": 5}

# Comprobar que /precio va a devolver el producto sí existe en el catálogo
def test_precio_encontrado(cliente, monkeypatch):
        def simular_get(*args, **kwargs):
                return RespuestaFalsa()

        monkeypatch.setattr(inventario.requests, "get", simular_get)

        respuesta = cliente.get("/precio/1")
        datos = respuesta.get_json()

        assert respuesta.status_code == 200
        assert datos["nombre"] == "batarang"

def test_precio_sku_desconocido(cliente, monkeypatch):
        def simular_get(*args, **kwargs):
                return RespuestaFalsa()

        monkeypatch.setattr(inventario.requests, "get", simular_get)

        respuesta = cliente.get("/precio/999")

        # app.py devolverá 200 con un objeto vacío {} en vez de 404
        assert respuesta.status_code == 200
        assert respuesta.get_json() == {}

# Conducta cuando el catálogo está caído o no hay conexión.
def test_precio_catalogo_caido(cliente):
        respuesta = cliente.get("/precio/1")

        assert respuesta.status_code == 200
        assert respuesta.get_json() == {}

# Comporbación de la ruta/diagnostico sin ejecutar el comando ping del sistema
def test_diagnostico(cliente, monkeypatch):
        # Función falsa que sustituye a subprocess.check_output y va a devolver bytes como ping
        def simular_ping(*args, **kwargs):
                return b"pong"

        monkeypatch.setattr(inventario.subprocess, "check_output", simular_ping)

        # Simular un GET con un parametro de consulta
        respuesta = cliente.get("/diagnostico?host=catalogo")

        assert respuesta.status_code == 200
        assert respuesta.data == b"pong"
