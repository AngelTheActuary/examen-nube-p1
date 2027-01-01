# Autor: Omega
# Fecha: 2026-12-31
# Propósito: Enrutador de avisos con deduplicación, críticas, vigilancia y persistencia en SQLite.

import hashlib  # Va a generarnos yun resúmen
import json
import os
import re
import signal
import sqlite3
import threading
import time  
from datetime import datetime, timezone  
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer  
from urllib.parse import parse_qs, urlsplit  

def leer_entero_env(nombre, defecto, minimo=0, maximo=None):
    """Validación de número entero"""
    valor_texto = os.environ.get(nombre, str(defecto)).strip()
    try:
        valor = int(valor_texto)
    except ValueError as error:
        # Si ponen un texto que no es claro se va a detener
        raise ValueError(f"La variable {nombre} debe ser un entero válido (se recibió {valor_texto!r}).") from error

    if valor < minimo:
        raise ValueError(f"La variable {nombre} no puede ser menor que {minimo}.")
    if maximo is not None and valor > maximo:
        raise ValueError(f"La variable {nombre} no puede ser mayor que {maximo}.")
    return valor

PUERTO = leer_entero_env("PORT", 9000, minimo=1, maximo=65535)
BD_RUTA = os.environ.get("BD_RUTA", "/datos/enrutador.db").strip() or "/datos/enrutador.db"
ESCALAR_SEGUNDOS = leer_entero_env("ESCALAR_SEGUNDOS", 300, minimo=0)
LATIDO_SEGUNDOS = leer_entero_env("LATIDO_SEGUNDOS", 600, minimo=0)
REVISAR_SEGUNDOS = 5
MAXIMO_BYTES = 1_000_000
PATRON_CANAL = re.compile(r"[a-z0-9-]{1,40}")
ESTADOS_VALIDOS = ("firing", "resolved")
ARRANQUE = time.time()

## SQLIte
def preparar_base_datos(ruta):
    """Va a abrir la base da datos en SQLite y crear los índices"""
    if ruta != ":memory:":
        carpeta = os.path.dirname(ruta)
        if carpeta and not os.path.exists(carpeta):
            os.makedirs(carpeta, exist_ok=True)

    # COnexión compiartida con los hilos de HTTP y el vigilante
    conexion = sqlite3.connect(ruta, check_same_thread=False)

    # executescript va a correr varias sentencias SQL
    conexion.executescript("""
    -- Tabla principal: guarda el historial de cada aviso recibido o escalado
    CREATE TABLE IF NOT EXISTS avisos (
        id INTEGER PRIMARY KEY,      
        huella TEXT NOT NULL,        
        canal TEXT NOT NULL,         
        alerta TEXT NOT NULL,        
        severidad TEXT NOT NULL,     
        hora REAL NOT NULL,          
        cierre REAL                  
    );

    -- Para evitar avisos duplicados
    CREATE UNIQUE INDEX IF NOT EXISTS aviso_abierto
        ON avisos (huella, canal)
        WHERE cierre IS NULL;

    CREATE TABLE IF NOT EXISTS latido (
        id INTEGER PRIMARY KEY CHECK (id = 1),
        hora REAL NOT NULL
    );

    INSERT OR IGNORE INTO latido VALUES (1, 0);
    """)
    return conexion


# Candado (mutex): asegura que solo un hilo use la base de datos a la vez
candado = threading.Lock()

bd = preparar_base_datos(BD_RUTA)
fin = threading.Event()

def formatear_fecha_iso(marca_tiempo):
    """Va a convertir la fecha estilo UNIX  auna fecha normal"""
    if marca_tiempo is None:
        return None
    return datetime.fromtimestamp(marca_tiempo, timezone.utc).isoformat(timespec="seconds")


def generar_huella(alerta_dict, etiquetas):
    huella_recibida = alerta_dict.get("fingerprint")
    if huella_recibida is not None and str(huella_recibida).strip() != "":
        return str(huella_recibida).strip()

    texto_etiquetas = json.dumps(etiquetas, sort_keys=True).encode("utf-8")
    
    return hashlib.sha256(texto_etiquetas).hexdigest()[:16]


def imprimir_log(datos):
    print(json.dumps(datos, ensure_ascii=False), flush=True)

def registrar(huella, canal, alerta, severidad, ahora):
    """Para insertar un nuevo aviso en SQL"""
    cursor = bd.execute(
        "INSERT OR IGNORE INTO avisos (huella, canal, alerta, severidad, hora) VALUES (?, ?, ?, ?, ?)",
        (huella, canal, alerta, severidad, ahora),
    )
    # cursor.rowcount va a marcar 1 si se insertó y 0 si se duplicó
    if cursor.rowcount > 0:
        imprimir_log({
            "canal": canal,
            "alerta": alerta,
            "severidad": severidad,
            "huella": huella,
        })


def cerrar(huella, ahora):
    """Va a marcar como resultos los avisos que estén abietrtos y tengan la misma huella"""
    bd.execute(
        "UPDATE avisos SET cierre = ? WHERE huella = ? AND cierre IS NULL",
        (ahora, huella),
    )


def leer_alertas(datos):
    """Va a averificar qiue el JSON tenga la estructura esperada"""
    if not isinstance(datos, dict):
        raise ValueError("el cuerpo JSON debe ser un objeto")

    lista_alertas = datos.get("alerts")
    if not isinstance(lista_alertas, list):
        raise ValueError("falta la lista alerts")

    # Se guardaron las alertas
    alertas_limpias = []
    for indice, alerta_raw in enumerate(lista_alertas):
        if not isinstance(alerta_raw, dict):
            raise ValueError(f"el elemento alerts[{indice}] debe ser un objeto")

        estado = alerta_raw.get("status")
        if estado not in ESTADOS_VALIDOS:
            raise ValueError(f"status inválido en alerts[{indice}]: debe ser firing o resolved")

        etiquetas = alerta_raw.get("labels")
        if not isinstance(etiquetas, dict):
            raise ValueError(f"faltan labels válidas en alerts[{indice}]")

        nombre_alerta = etiquetas.get("alertname")
        if not isinstance(nombre_alerta, str) or not nombre_alerta.strip():
            raise ValueError(f"falta alertname válido en alerts[{indice}]")

        severidad_raw = etiquetas.get("severidad")
        severidad = str(severidad_raw).strip() if severidad_raw is not None and str(severidad_raw).strip() else "ninguna"
        huella = generar_huella(alerta_raw, etiquetas)

        alertas_limpias.append((estado, huella, nombre_alerta.strip(), severidad))

    return alertas_limpias


def recibir(canal, alertas):
    """Va a procesar las alertas de HTTP en una petición"""
    ahora = time.time()
    with candado, bd:
        for estado, huella, alerta, severidad in alertas:
            if estado == "resolved":
                cerrar(huella, ahora)
                continue

            registrar(huella, canal, alerta, severidad, ahora)

            if alerta == "Vigilante":
                bd.execute("UPDATE latido SET hora = ? WHERE id = 1", (ahora,))
                cerrar("latido-perdido", ahora)


def revisar():
    """Va a escalar las alertas vencidas y detectará si llegó el vigilante o no"""
    ahora = time.time()
    with candado, bd:
        limite_tiempo = ahora - ESCALAR_SEGUNDOS
        pendientes = bd.execute(
            """SELECT huella, alerta FROM avisos
               WHERE cierre IS NULL
                 AND severidad = 'critica'
                 AND canal != 'emergencia'
               GROUP BY huella
               HAVING MIN(hora) <= ? AND SUM(canal = 'escalado') = 0""",
            (limite_tiempo,),
        ).fetchall()

        for huella, alerta in pendientes:
            registrar(huella, "escalado", alerta, "critica", ahora)

        # Usé max(ultimo_latido, ARRANQUE) para contar cuándo encendió el servicio o si el enrutador estuvo más tiempo apagado
        fila_latido = bd.execute("SELECT hora FROM latido WHERE id = 1").fetchone()
        ultimo_latido = fila_latido[0] if fila_latido else 0.0
        referencia = max(ultimo_latido, ARRANQUE)

        if ahora - referencia >= LATIDO_SEGUNDOS:
            registrar("latido-perdido", "emergencia", "LatidoPerdido", "critica", ahora)


def avisos():
    """Va a hacer la consulta y devolución de los últimos 50 avisos"""
    with candado:
        filas = bd.execute(
            """SELECT canal, alerta, severidad, huella, hora, cierre
               FROM avisos
               ORDER BY id DESC
               LIMIT 50"""
        ).fetchall()

    resultado = []
    for canal, alerta, severidad, huella, hora, cierre in filas:
        # va a tner una fecha el cierre si se llegó a resolver, de lp contrario va a mandar un NaN
        estado = "resuelto" if cierre is not None else "disparando"
        resultado.append({
            "canal": canal,
            "estado": estado,
            "hora": formatear_fecha_iso(hora),
            "cierre": formatear_fecha_iso(cierre),
            "alerta": alerta,
            "severidad": severidad,
            "huella": huella,
        })
    return resultado


def metricas():
    """Va a generar el texto en Prometheus"""
    # SQLite va a permitir que los contadores no lleguen a 0
    with candado:
        conteos = bd.execute(
            "SELECT canal, COUNT(*), COUNT(cierre) FROM avisos GROUP BY canal ORDER BY canal"
        ).fetchall()
        escalados = bd.execute(
            "SELECT COUNT(*) FROM avisos WHERE canal = 'escalado'"
        ).fetchone()[0]
        fila_latido = bd.execute("SELECT hora FROM latido WHERE id = 1").fetchone()
        ultimo_latido = fila_latido[0] if fila_latido else 0.0

    lineas = [
        "# HELP enrutador_avisos_total son avisos que se empezaron a disparar o se resolvieron",
        "# TYPE enrutador_avisos_total counter",
    ]
    for canal, total_disparados, total_resueltos in conteos:
        lineas.append(f'enrutador_avisos_total{{canal="{canal}",estado="disparando"}} {total_disparados}')
        lineas.append(f'enrutador_avisos_total{{canal="{canal}",estado="resuelto"}} {total_resueltos}')

    lineas.extend([
        "# HELP enrutador_escalados_total Alertas críticas reenviadas al canal de estatdo",
        "# TYPE enrutador_escalados_total counter",
        f"enrutador_escalados_total {escalados}",
        "# HELP enrutador_ultimo_latido_timestamp_seconds es la hora del último vigilante y será 0 si no ha llegado aún",
        "# TYPE enrutador_ultimo_latido_timestamp_seconds gauge",
        f"enrutador_ultimo_latido_timestamp_seconds {ultimo_latido:.3f}",
    ])
    return "\n".join(lineas) + "\n"

# Servidor HTTP que va a recibir peticiones de Alert Manager y Prometheus

class Enrutador(BaseHTTPRequestHandler):
    """Va a manejar peticiones HTTP donde cada petición corre su propio hilo"""
    # TIEMPO límite en segundos
    timeout = 10

    def responder(self, codigo, cuerpo, tipo="text/plain; charset=utf-8"):
        """Armará y enviará la repsuesta HTTP"""
        datos = cuerpo.encode("utf-8")
        try:
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(datos)))
            self.end_headers()
            self.wfile.write(datos)
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            pass

    def obtener_canal(self, query_string):
        """Va a va;aidar y sacar el patron ?canal de la URL y verificar el canal"""
        valores = parse_qs(query_string).get("canal", ["sin-canal"])
        canal = valores[0]
        # fullmatch va a revisar que toda la cadena coincida
        if not PATRON_CANAL.fullmatch(canal):
            return None
        return canal

    def leer_largo_cuerpo(self):
        """Para saber cyuáñtis bytes leer y evitar payloads"""
        largo_texto = self.headers.get("Content-Length", "").strip()
        if not (largo_texto.isascii() and largo_texto.isdigit()):
            return None
        largo = int(largo_texto)
        if largo <= 0 or largo > MAXIMO_BYTES:
            return None
        return largo

    def do_GET(self):
        """Va a atender peticiones de consulta"""
        ruta = urlsplit(self.path).path
        if ruta == "/salud":
            self.responder(200, "ok")
        elif ruta == "/avisos":
            cuerpo = json.dumps(avisos(), ensure_ascii=False, indent=2) + "\n"
            self.responder(200, cuerpo, "application/json")
        elif ruta == "/metrics":
            self.responder(200, metricas(), "text/plain; version=0.0.4; charset=utf-8")
        else:
            self.responder(404, "no encontrado")

    def do_POST(self):
        """Atenderá envíos de alerta enviados por Alert manager"""
        url = urlsplit(self.path)
        if url.path != "/alerta":
            self.responder(404, "no encontrado")
            return

        # Se va a validar el canal que viene en ?canal=
        canal = self.obtener_canal(url.query)
        if canal is None:
            self.responder(400, "canal inválido")
            return

        # Se va a validar el tamaño del cuerpo
        largo = self.leer_largo_cuerpo()
        if largo is None:
            self.responder(400, "tamaño inválido")
            return

        # Se van a leer los bytes del socket HTTP
        try:
            cuerpo_bytes = self.rfile.read(largo)
        except OSError:
            self.responder(400, "error al leer el cuerpo")
            return

        # Se va a comporbar que hallan llegado todos los bytes en Content-Length
        if len(cuerpo_bytes) != largo:
            self.responder(400, "cuerpo incompleto")
            return

        # Se decoficca y válida la estructura
        try:
            texto_json = cuerpo_bytes.decode("utf-8")
            datos = json.loads(texto_json)
            alertas = leer_alertas(datos)
        except (UnicodeDecodeError, ValueError) as error:
            self.responder(400, f"aviso inválido: {error}")
            return

        # Se va a guardar en SQLite
        recibir(canal, alertas)
        self.responder(200, "recibido")


## HILO VIGILANTE en segundo plano

def vigilar():
    """corre revisar() cada cierto tiempo"""
    while not fin.wait(REVISAR_SEGUNDOS):
        try:
            revisar()
        except sqlite3.Error as error:
            print(f"no se pudo revisar: {error}", flush=True)


def iniciar_servidor():
    """Creará el servidor HTTP"""
    servidor = ThreadingHTTPServer(("0.0.0.0", PUERTO), Enrutador)

    def apagar(senal, marco):
        """Manejador de señales"""
        # Se avisará al hijo vigilante que pare
        fin.set()
        # servidor.shutdown() se debe llamar desde otro hilo
        threading.Thread(target=servidor.shutdown, daemon=True).start()

    # Registro de función cuando Docker o la terminal pidan parar
    signal.signal(signal.SIGTERM, apagar)
    signal.signal(signal.SIGINT, apagar)

    threading.Thread(target=vigilar, daemon=True).start()
    try:
        servidor.serve_forever()
    finally:
        servidor.server_close()
        with candado:
            bd.close()
        print("apagado ordenado", flush=True)

if __name__ == "__main__":
    iniciar_servidor()
