# Autor: Omega
# Fecha: 2026-12-30
# Aqui se van a contar la speticiones y armar el texto en formato Prometheus para /metrics

#Agregué estos en 4.1
import time
import math
from multiprocessing import get_context 
##

from multiprocessing import get_context

from flask import g, request

# usar la memoria compartida con 1 fork para que los dos workers de gunicorn sumen en el mismo lado
memoria=get_context("fork")

# arreglo de 600 casillas una por cada código HTTP
# "Q" es unsigned long long
SOLICITUDES=memoria.Array("Q", 600)

# empezará en nan porque cuando se arranca no se consulta el catálogo luego luego
DEPENDENCIA_ARRIBA=memoria.Value("d", float("nan"))

## Agregué esto en 4.1
# Aquí pongo los límtes del histograma
LIMITES = (0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5)
ETIQUETAS_LIMITES = (*LIMITES, "+Inf")

# Memoria compartida para los dos workers
CUBETAS = memoria.Array("Q", len(LIMITES) + 1)
DURACION_SUMA = memoria.Value("d", 0.0)


def validar_segundos(segundos):
    """Va a validar que la duración tenga un número mayor a 0"""
    if isinstance(segundos, bool) or not isinstance(segundos, (int, float)):
        raise TypeError("La duración debe ser un número (int o float).")
        
    valor = float(segundos)

    if math.isnan(valor) or math.isinf(valor):
        raise ValueError("La duración no debe ser NaN ni tamposo debe ser infinito")
    if valor < 0:
        raise ValueError("La duración no puede ser negativa.")

    return valor


def buscar_indice_cubeta(segundos):
    """Va a recorrer los límites para esa cllasilla"""
    for indice, limite in enumerate(LIMITES):
        if segundos <= limite:
            return indice
    return len(LIMITES)


# Esta función es la primera que se va a ajecutar y sera antes de que se atiendas las peticiones
def iniciar():
    """Va a aguardar la inicial de la petición"""
    g.inicio = time.perf_counter()


def observar(segundos):
    """Va a sumar una observación de duración en las cubetas y en el acumulador."""
    valor = validar_segundos(segundos)
    indice = buscar_indice_cubeta(valor)

    # Usamos un solo candado para que las cubetas y la suma total cambien juntas
    with CUBETAS.get_lock():
        CUBETAS[indice] += 1
        DURACION_SUMA.value += valor


def histograma():
    """Esto va a crear del histograma en el formato de texto de Prometheus."""
    with CUBETAS.get_lock():
        cubetas = list(CUBETAS)
        suma = DURACION_SUMA.value

    # Para que promewtheus pueda identificar el tipo de métrica
    lineas = [
        "# HELP tienda_duracion_segundos Duración de las solicitudes en segundos.",
        "# TYPE tienda_duracion_segundos histogram",
    ]

    # Las cubetas en Prometheus son acumulativas
    acumulado = 0
    for limite, cantidad in zip(ETIQUETAS_LIMITES, cubetas):
        acumulado += cantidad
        lineas.append(f'tienda_duracion_segundos_bucket{{le="{limite}"}} {acumulado}')

    # Suma total de segundos y cantidad total de peticiones registradas
    lineas.append(f"tienda_duracion_segundos_sum {suma}")
    lineas.append(f"tienda_duracion_segundos_count {acumulado}")

    return lineas
#### TERMINÉ 4.1

# ESts función se va a ejcutar en Flask después de cada petición
def contar(respuesta):
        # no se tomé en cuneta /salud ni /metrics
        if request.path not in ("/salud", "/metrics"):
                # getlock lo que va a hacer es no pisen el número al mismo tiempo los 2 procesos
                with SOLICITUDES.get_lock():
                        SOLICITUDES[respuesta.status_code]+=1
                # Lo agregué en 4.1
                observar(time.perf_counter()-g.inicio)
        return respuesta

# Va a guardar 1 si el cátalofo contestó bien o 0 si falló
def anotar_catalogo(arriba):
        if arriba:
                DEPENDENCIA_ARRIBA.value=1
        else:
                DEPENDENCIA_ARRIBA.value=0

def texto():
        lineas = [
                "# HELP tienda_solicitudes_total Solicitudes respondidas por código HTTP.",
                "# TYPE tienda_solicitudes_total counter",
        ]

        # Recorre los 600 códsigfos y se arreglas los que tienen al menos una petición
        for codigo, total in enumerate(SOLICITUDES):
                if total>0:
                        lineas.append(f'tienda_solicitudes_total{{codigo="{codigo}"}} {total}')

        # al final se va a meter el gauge de si el catálogo esta arriba o abajo
        lineas.append("# HELP tienda_dependencia_arriba 1 si la última consulta al catálogo funcionó.")
        lineas.append("# TYPE tienda_dependencia_arriba gauge")
        lineas.append(f"tienda_dependencia_arriba {DEPENDENCIA_ARRIBA.value}")

        # prometheus va a esperar un salto de l inea al final
        # Agregué esto en 4.1
        lineas+=histograma()

        return "\n".join(lineas)+"\n"
