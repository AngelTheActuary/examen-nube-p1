# Autor: Omega
# Fecha: 2026-12-18
# Propósito: Pruebas para ha cer una revisión si /carga va rehacer datos inválidos

import pytest
import app as inventario

# Aquí estarán los casos de pruebas con YAML
# tuve problemas al no poner muchos espacios despues de sku y antes de cantidad, por eso puse un espacio y un tab
CARGAS_INVALIDAS = {
	"cantidad_negativa": "items:\n  - sku: A1\n    cantidad: -5\n",
	"cantidad_texto": "items:\n  - sku: A1\n    cantidad: muchos\n",
	"items_no_lista": "items: hola\n",
	"sku_numero": "items:\n  - sku: 123\n    cantidad: 5\n",
	"sin_items": "producto: A1\n",
	"yaml_roto": "items: [",
	"objeto_python": "!!python/object/apply:os.getcwd []\n",
        "cantidad_booleana": "items:\n  - sku: A1\n    cantidad: true\n",
}

# Parametize va servur para no copiar la misma prueba 7 veces
@pytest.mark.parametrize("cuerpo", CARGAS_INVALIDAS.values(), ids=CARGAS_INVALIDAS.keys())
def test_p1_carga_invalida(cliente, cuerpo):
	respuesta=cliente.post(
		"/carga",
		data=cuerpo,
		headers={"X-Api-Key": inventario.API_KEY},
		content_type="application/yaml",
	)
	# Va a regresar 400 en regresar
	assert respuesta.status_code==400

# P2, Aqu í hago ua prueba de que pasa si mandan un host anormal como haceidno una inyección de comando o intentando corromper alfo y no se ejecute subprocess.check_output
def test_p2_host_invalido(cliente, monkeypatch):
        # llamadas ahí se va a guardar los comandos que la ruta quiera ejecutar
        llamadas=[]

        # esta será una función falsa
        def guardar_comando(comando, **kwargs):
                llamadas.append(comando)
                return b"pong"

        monkeypatch.setattr("subprocess.check_output", guardar_comando)

        # ejecución del comando ping y el coimando whoami
        respuesta=cliente.get("/diagnostico?host=catalogo; whoami")

        assert respuesta.status_code==400
        assert llamadas==[]

# P2 prueba de si el servicio está en la lista permitida y responde, se revisará el puerto con el socket
def test_p2_servicio_ok(cliente, monkeypatch):
        # aquí voy a guaradr a que host y puerto se intenta conectar
        intentos=[]

        class SocketFalso:
                def __enter__(self):
                        return self

                def __exit__(self, *args):
                        return False

        # Esta es una función falsa que simula que el puerto contestó sin usar la red
        def conectar_falso(direccion, timeout):
                intentos.append(direccion)
                return SocketFalso()

        monkeypatch.setattr("socket.create_connection", conectar_falso)

        respuesta=cliente.get("/diagnostico?host=catalogo")

        assert respuesta.status_code==200
        # aquí se revisa si se usó el puerto correcto de los que estáñ en la lista
        assert intentos==[("catalogo", 5000)]

# P2: aquí se prueba que si el piuerto está cerrado o el servicio no responde, con esto se regrese a 502 en vez de esconder el fallo
def test_p2_servicio_sin_respuesta(cliente, monkeypatch):
        # se simula un servicio caído
        def fallar_conexion(direccion, timeout):
                raise ConnectionRefusedError("puerto cerrado")

        monkeypatch.setattr("socket.create_connection", fallar_conexion)

        respuesta=cliente.get("/diagnostico?host=catalogo")

        assert respuesta.status_code == 502
