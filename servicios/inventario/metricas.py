# Autor: Omega
# Fecha: 2026-12-30
# Aqui se van a contar la speticiones y armar el texto en formato Prometheus para /metrics

from multiprocessing import get_context

from flask import request

# usar la memoria compartida con 1 fork para que los dos workers de gunicorn sumen en el mismo lado
memoria=get_context("fork")

# arreglo de 600 casillas una por cada código HTTP
# "Q" es unsigned long long
SOLICITUDES=memoria.Array("Q", 600)

# empezará en nan porque cuando se arranca no se consulta el catálogo luego luego
DEPENDENCIA_ARRIBA=memoria.Value("d", float("nan"))

# ESts función se va a ejcutar en Flask después de cada petición
def contar(respuesta):
        # no se tomé en cuneta /salud ni /metrics
        if request.path not in ("/salud", "/metrics"):
                # getlock lo que va a hacer es no pisen el número al mismo tiempo los 2 procesos
                with SOLICITUDES.get_lock():
                        SOLICITUDES[respuesta.status_code]+=1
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
        return "\n".join(lineas)+"\n"
