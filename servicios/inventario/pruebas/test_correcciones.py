# Autor: Omega
# Fecha: 2026-12-18
# Propósito: Pruebas para ha cer una revisión si /carga va rehacer datos inválidos

import sqlite3
# lo agregué en p4
import hmac
from pathlib import Path
# end p4
# agregué en P6
import os
from contextlib import closing
# end p6

# agregué estas dos librerías en 2.4
import ast
from multiprocessing import get_context
import runpy
# -- 

import pytest
import runpy
import config
import requests
import datos as almacen
import metricas
import app as inventario

# Carpeta donde viven app.py, el Dockerfile y gunicorn.conf.py
CARPETA = Path(inventario.__file__).parent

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
                headers={"X-Api-Key": config.API_KEY},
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

# P3: probamos que un SKU con SQL adentro se tome como texto y no como parte de la consulta
def test_p3_existencias_inyeccion(cliente):
    # Con el código viejo, la comilla cierra el texto y UNION agrega una fila inventada
    respuesta = cliente.get("/existencias/x' UNION SELECT 999 --")

    assert respuesta.status_code == 200
    # Ese SKU no existe, así que lo correcto es cantidad 0
    assert respuesta.get_json()["cantidad"] == 0


# P3: probamos que /carga guarde la cantidad que mandamos y no la que viene escondida en el SKU
def test_p3_carga_inyeccion(cliente):
    # El SKU trae su propia cantidad (999) y -- vuelve comentario el resto del SQL
    cuerpo = "items:\n  - sku: \"A1', 999) --\"\n    cantidad: 5\n"

    respuesta = cliente.post(
        "/carga",
        data=cuerpo,
        headers={"X-Api-Key": config.API_KEY},
        content_type="application/yaml",
    )

    assert respuesta.status_code == 200
    # Nadie cargó el SKU A1, solo ese texto raro completo
    consulta = cliente.get("/existencias/A1")
    assert consulta.get_json()["cantidad"] == 0


# P3: probamos que la conexión a la base se cierre después de cada petición
def test_p3_conexion_cerrada(cliente, monkeypatch):
    # Aquí guardamos las conexiones que abra la ruta para revisarlas al final
    conexiones = []
    db_original = almacen.db

    def db_vigilada():
        con = db_original()
        conexiones.append(con)
        return con

    monkeypatch.setattr(almacen, "db", db_vigilada)

    cliente.get("/existencias/A1")
    cliente.post(
        "/carga",
        data="items:\n  - sku: A1\n    cantidad: 5\n",
        headers={"X-Api-Key": config.API_KEY},
        content_type="application/yaml",
    )

    assert len(conexiones) == 2
    for con in conexiones:
        # SQLite lanza ProgrammingError si usamos una conexión que ya está cerrada
        with pytest.raises(sqlite3.ProgrammingError):
            con.execute("SELECT 1")

# P3: probamos que si un artículo falla al guardarse, no se quede guardado ninguno
def test_p3_todo_o_nada(cliente):
    # El segundo número es válido para Python, pero no cabe en un entero de SQLite
    cuerpo = (
        "items:\n"
        "  - sku: A1\n    cantidad: 5\n"
        "  - sku: B2\n    cantidad: 99999999999999999999\n"
    )

    cliente.post(
        "/carga",
        data=cuerpo,
        headers={"X-Api-Key": config.API_KEY},
        content_type="application/yaml",
    )

    # A1 iba primero y era correcto, pero la carga completa falló
    assert cliente.get("/existencias/A1").get_json()["cantidad"] == 0

# P4: es para revisar la llave en app.py y en el Dockerfile
@pytest.mark.parametrize("archivo", ["app.py", "config.py", "datos.py", "rutas.py", "Dockerfile"])
def test_p4_llave_fuera_del_repositorio(archivo):
        # Para leer el archivo como texto y la busco para no dehjarle en el test
        texto = (Path(inventario.__file__).parent / archivo).read_text()

        assert "-PRODUCCION" not in texto

def test_p4_llave_desde_archivo(tmp_path, monkeypatch):
        secreto=tmp_path / "secreto"
        secreto.write_text("llave-del-archivo\n")
        monkeypatch.setenv("API_KEY_FILE", str(secreto))

        assert config.leer_llave()=="llave-del-archivo"
# P4 aquí se verifica que en la comparación de la API KEY use hmac.compare_digest (para evitar posicles ayaques)
def test_p4_tiempo_constante(cliente, monkeypatch):
        comparaciones=[]
        comparar_original=hmac.compare_digest

        def comparar_vigilado(a,b):
                comparaciones.append((a,b))
                return comparar_original(a,b)

        monkeypatch.setattr("hmac.compare_digest", comparar_vigilado)

        respuesta=cliente.post("/carga", headers={"X-Api-Key": "llave-falsa"})

        assert respuesta.status_code==403
        assert len(comparaciones)==1

# Pruba mandando la letra ñ en el header y esperar a que devuelva 403 y no caiga en error 500
def test_p4_llave_con_acentos(cliente):
        respuesta=cliente.post("/carga", headers={"X-Api-Key": "contraseña"})

        assert respuesta.status_code==403

# P5 Verificar que se halla quitado el serviudor de prueba y el debug en app.py
def test_p5_sin_servidor_de_desarrollo():
        ruta_app = CARPETA / "app.py"
        contenido = ruta_app.read_text(encoding="utf-8")

        # Lo que no debe aparecer en producción
        prohibido = ["app.run(", "debug=True"]
        for texto in prohibido:
                assert texto not in contenido, f"Aún hay {texto} dentro de app.py"

# P5: checar que Dockerfile levante gunicorn en forma de lista (exec) en app.py
def test_p5_dockerfile_usa_gunicorn():
        ruta_docker = CARPETA / "Dockerfile"
        lineas = ruta_docker.read_text(encoding="utf-8").splitlines()
        cmd_esperado = 'CMD ["gunicorn", "--config", "gunicorn.conf.py", "app:app"]'

        assert cmd_esperado in lineas

# P5 por esto no me corrió P5 bien
def test_p5_configuracion_de_gunicorn():
    # run_path ejecuta el archivo y regresa sus variables en un diccionario
    configuracion = runpy.run_path(str(CARPETA / "gunicorn.conf.py"))

    assert configuracion["workers"] == 2
    assert configuracion["timeout"] == 30
    assert configuracion["graceful_timeout"] == 10

# P6 checar que la ruta de BD venga de la vabriale de DB_RUTA
def test_p6_ruta_desde_variable():
        ruta_env=os.environ.get("DB_RUTA")
        assert config.DB_RUTA == ruta_env

# P6 comvservar datos
def test_p6_reinicio_conserva_datos(cliente):
        with closing(almacen.db()) as con:
                con.execute("INSERT INTO existencias VALUES (?, ?)", ("A1", 5))
                con.commit()

        almacen.crear_esquema()

        respuesta = cliente.get("/existencias/A1")
        datos = respuesta.get_json()
        assert datos["cantidad"]==5

# P6 verificación en gunicorn .conf.py que preload_app esté en True para cargar la app
def test_p6_carga_unica():
        ruta_conf=str(CARPETA / "gunicorn.conf.py")
        config = runpy.run_path(ruta_conf)

        assert config.get("preload_app") is True

# P6: abrir una conexión ya no debe crear la tabla
def test_p6_conexion_no_crea_tabla(tmp_path, monkeypatch):
        monkeypatch.setattr(config, "DB_RUTA", str(tmp_path / "vacia.db"))

        with closing(almacen.db()) as con:
                # sqlite_master es la lista de tablas que guarda SQLite
                tablas = con.execute("SELECT name FROM sqlite_master").fetchall()

        assert tablas == []

# P7: la consulta al catálogo debe tener límite de tiempo y no apagar los certificados
def test_p7_limite_de_tiempo(cliente, monkeypatch):
    opciones = []

    def catalogo_falso(url, **kwargs):
        opciones.append(kwargs)
        raise requests.Timeout("tardó demasiado")

    monkeypatch.setattr(requests, "get", catalogo_falso)
    cliente.get("/precio/1")

    assert opciones == [{"timeout": 2}]


# P8: con el catálogo caído, el cliente recibe 502 y no un 200 vacío
def test_p8_catalogo_caido(cliente):
    assert cliente.get("/precio/1").status_code == 502


# P8: un SKU que no existe es 404
def test_p8_sku_desconocido(cliente, monkeypatch):
    class CatalogoFalso:
        def raise_for_status(self):
            pass

        def json(self):
            return [{"id": 1, "nombre": "Cuaderno", "precio": 45}]

    monkeypatch.setattr(
        requests, "get", lambda url, **kwargs: CatalogoFalso()
    )
    assert cliente.get("/precio/999").status_code == 404

# Solución del punto 2.3
def test_salud(cliente):
        # esta rita la voy a usar para ver si el servicio responde
        assert cliente.get("/salud").status_code==200

# 2.4 AGregué una alerta en rojo
# Aquí se chaca que config.py lance un error en caso de que no esté una variable de entorno
@pytest.mark.parametrize("variable", ["API_KEY_FILE", "DB_RUTA"])
def test_falta_variable(variable, monkeypatch):
        # se borra la variable durante esta prueba
        monkeypatch.delenv(variable)

        #Si no truena con RuntimeError y menciona la vairble, va a fallar el test
        with pytest.raises(RuntimeError, match=variable):
                runpy.run_path(str(CARPETA / "config.py"))

# 2.4: el SQL va a estar datos.py
def test_sql_solo_en_datos():
    texto = (CARPETA / "rutas.py").read_text(encoding="utf-8")

    for prohibido in ["sqlite3", "SELECT", "INSERT", "CREATE TABLE"]:
        assert prohibido not in texto, f"Aún hay {prohibido} en rutas.py"

# 2.4: ninguna función debe pasar de 30 líneas
@pytest.mark.parametrize("archivo", ["app.py", "config.py", "datos.py", "rutas.py"])
def test_funciones_cortas(archivo):
    # ast lee el código como un árbol, sin ejecutarlo
    arbol = ast.parse((CARPETA / archivo).read_text(encoding="utf-8"))

    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.FunctionDef):
            largo = nodo.end_lineno - nodo.lineno + 1
            assert largo <= 30, f"{nodo.name} tiene {largo} líneas"


# 2.4: app.py solo arma el servicio; las rutas y el SQL viven en otro lado
def test_app_solo_es_entrada():
    texto = (CARPETA / "app.py").read_text(encoding="utf-8")

    assert ".route(" not in texto

# 2.5 Sumar 1 al contador por código HTTP sin contar /salud ni /metrics
def test_metricas_cuentan_por_codigo(cliente):
        # Aqui se van a guardar cuántos 404 había nates de empezar la prueba
        antes = metricas.SOLICITUDES[404]

        # se pide una ruta que no existe (va a sumar un 404)
        cliente.get("/ruta-que-no-existe")
        # salud y /metrics no se deben contar en las méticas
        cliente.get("/salud")
        respuesta=cliente.get("/metrics")

        # checa que el contador subió exactamente en 1
        assert metricas.SOLICITUDES[404]==antes+1
        # checar que /metrics respondió bien (200 OK)
        assert respuesta.status_code==200
        # checar que el texto de salida traiga la metrica con el número nuevo
        assert f'tienda_solicitudes_total{{codigo="404"}}'
        # checar que venga el encabezado TYPE de prometheus como counter
        assert "# TYPE tienda_solicitudes_total counter" in respuesta.text

# 2.5 Cuándo el catalogo no responda, la metrica de dependendencia debe marcar 0
def test_metricas_dependencia(cliente):
        # se consulta un prevcio (como en pruebas de la red se encuentra apagado el cátalogo va a fallar"
        cliente.get("/precio/1")

        # se va a pedir /metrics y verificar que reporte la dependencia abajo (0)
        assert "tienda_dependencia_arriba 0" in cliente.get("/metrics").text

# 2.5 como gunicorn corre con 2 workers , se cehca que ambos compartan el mismo contador
def test_metricas_compartidas_entre_procesos(cliente):
        # se guarda el valor actual antes de lanzar el otro proceso
        antes=metricas.SOLICITUDES[404]

        # se cra un subproceso con un fork que pega a una trita inexistente (generara un 404)
        proceso=get_context("fork").Process(target=cliente.get, args=("/no-existe",))
        proceso.start()
        proceso.join() # se va a esperar a que el proceso hijo termine antes de revisar

        # aunque el 404 ocurrió en el otro porceso , aquí se debería ver el +1
        assert metricas.SOLICITUDES[404]==antes+1

# P1: la cantidad se revisa en todos los artículos, no solo en el último
@pytest.mark.parametrize("cuerpo, codigo", [
    ("items:\n  - sku: A1\n    cantidad: -5\n  - sku: B2\n    cantidad: 3\n", 400),
    ("items: []\n", 200),
], ids=["primero_malo", "lista_vacia"])
def test_p1_revisa_todos(cliente, cuerpo, codigo):
    respuesta = cliente.post(
        "/carga",
        data=cuerpo,
        headers={"X-Api-Key": config.API_KEY},
        content_type="application/yaml",
    )

    assert respuesta.status_code == codigo

## AGREGAMOS ETSO EN 4.1

# 4.1 El histograma cuenta cada petición y no incluye /salud ni /metrics
def test_histograma_de_duracion(cliente):
        antes=sum(metricas.CUBETAS)
        cliente.get("/no-existe")
        cliente.get("/salud")
        texto=cliente.get("/metrics").text
        assert sum(metricas.CUBETAS)==antes+1
        assert f"tienda_duracion_segundos_count {antes+1}" in texto
        assert f'tienda_duracion_segundos_bucket{{le="+Inf"}} {antes+1}' in texto

