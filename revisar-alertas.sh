#!/usr/bin/env bash
# Autor: Omega
# Fecha: 2026-12-31
# Propósito: Va a revisar todas las alertas definidas en Prometheus

set -euo pipefail
cd "$(dirname "$0")"
CARPETA_REGLAS="monitoreo/prometheus/reglas"
CARPETA_RUNBOOKS="runbooks"

# Arreglo con los encabezados de nivel 2 
APARTADOS_OBLIGATORIOS=(
    "¿Qué significa?"
    "¿Cómo lo confirmo?"
    "¿Qué hacer?"
    "¿Cuándo escalar?"
)

# Arreglo donde guardaremos la lista de archivos
ARCHIVOS_REGLAS=()

#Contenedores para el resumen final
total_alertas=0
errores=0

registrar_falla() {
    local mensaje="$1"
    echo "FALLA: $mensaje"
    errores=$((errores + 1))
}

validar_comando() {
    local comando="$1"
    if ! command -v "$comando" >/dev/null 2>&1; then
        echo "Error: no se encontró el comando '$comando' en el sistema." >&2
        exit 1
    fi
}

# Verifica herramientas y archivos
validar_entorno() {
    validar_comando awk
    validar_comando grep
    validar_comando basename
    validar_comando tr

    if [ ! -d "$CARPETA_REGLAS" ]; then
        echo "Error, NO existe la carpeta de reglas '$CARPETA_REGLAS'." >&2
        exit 1
    fi

    shopt -s nullglob
    ARCHIVOS_REGLAS=("$CARPETA_REGLAS"/*.yml)
    shopt -u nullglob

    if [ "${#ARCHIVOS_REGLAS[@]}" -eq 0 ]; then
        echo "Error, no encontramos archivos .yml en '$CARPETA_REGLAS'." >&2
        exit 1
    fi
}

extraer_alertas() {
    awk '
        BEGIN {
            OFS = "|"
        }

        # Imprime los datos de la alerta acumulada y limpia las variables para la siguiente
        function guardar_alerta() {
            if (nombre_alerta != "") {
                # Si faltó alguna URL ponemos "-" para que no queden columnas vacías al leer
                url_guia = (runbook != "") ? runbook : "-"
                url_tablero = (dashboard != "") ? dashboard : "-"
                print archivo, nombre_alerta, url_guia, url_tablero
            }
            nombre_alerta = ""
            runbook = ""
            dashboard = ""
        }

        # FNR == 1 ocurre en la primera línea de cada archivo; cerramos lo que quedó del anterior
        FNR == 1 {
            guardar_alerta()
            archivo = FILENAME
        }

        # Quitamos retorno de carro (\r) por si algún .yml se editó en Windows
        {
            sub(/\r$/, "")
        }

        # Ignoramos comentarios YAML para no leer reglas o URLs desactivadas
        /^[[:space:]]*#/ {
            next
        }

        # Cuando empieza otra alerta, recording rule o grupo, cerramos la alerta anterior
        /^[[:space:]]*-[[:space:]]*(alert|record|name):/ {
            guardar_alerta()
        }

        # Tomamos el tercer campo ("- alert: Nombre") para ignorar comentarios al final de línea
        /^[[:space:]]*-[[:space:]]*alert:/ {
            nombre_alerta = $3
        }

        # Solo guardamos anotaciones cuando ya estamos dentro de un bloque "alert"
        nombre_alerta != "" && $1 == "runbook_url:" {
            runbook = $2
        }
        nombre_alerta != "" && $1 == "dashboard_url:" {
            dashboard = $2
        }

        # Al terminar todos los archivos, volcamos la última alerta que quedó en memoria
        END {
            guardar_alerta()
        }
    ' "${ARCHIVOS_REGLAS[@]}" | tr -d "\"'"
}

# Va revisar que exiats el archivo markdown
revisar_runbook() {
    local etiqueta_alerta="$1"
    local ruta_runbook="$2"

    # Si el archivo no existe, no tiene caso buscar sus partados
    if [ ! -f "$ruta_runbook" ]; then
        registrar_falla "$etiqueta_alerta: no existe $ruta_runbook"
        return
    fi

    # Se verifican los permismos de lectura antes de pasar grep
    if [ ! -r "$ruta_runbook" ]; then
        registrar_falla "$ruta_runbook: no tiene permisos de lectura"
        return
    fi

    # Se comprueba que cada apartado obligatorio tenga ##
    local apartado
    for apartado in "${APARTADOS_OBLIGATORIOS[@]}"; do
        if ! grep -qxF "## $apartado" "$ruta_runbook"; then
            registrar_falla "$ruta_runbook: falta el apartado '$apartado'"
        fi
    done
}

# Valida las anotaciones
revisar_alerta() {
    local archivo="$1"
    local nombre_alerta="$2"
    local url_guia="$3"
    local url_tablero="$4"

    local nombre_archivo
    nombre_archivo="$(basename "$archivo")"
    local etiqueta_alerta="$nombre_alerta ($nombre_archivo)"
    local ruta_runbook="$CARPETA_RUNBOOKS/$nombre_alerta.md"

    if [ "$url_guia" = "-" ] || [[ "$url_guia" != */"$ruta_runbook" ]]; then
        registrar_falla "$etiqueta_alerta: runbook_url ausente o no termina en $ruta_runbook"
    fi

    # dashboard y enlace de tablero
    if [ "$url_tablero" = "-" ] || [[ "$url_tablero" != http*/d/* ]]; then
        registrar_falla "$etiqueta_alerta: falta dashboard_url o no apunta a http.../d/..."
    fi

    revisar_runbook "$etiqueta_alerta" "$ruta_runbook"
}

main() {
    validar_entorno

    # Se guarda la salida
    local salida_alertas
    salida_alertas="$(extraer_alertas)"

    # Se lee cada línea y se revisa cada alerta
    if [ -n "$salida_alertas" ]; then
        local archivo nombre_alerta url_guia url_tablero
        while IFS='|' read -r archivo nombre_alerta url_guia url_tablero || [ -n "$archivo" ]; do
            total_alertas=$((total_alertas + 1))
            revisar_alerta "$archivo" "$nombre_alerta" "$url_guia" "$url_tablero"
        done <<< "$salida_alertas"
    fi

    # Si no detecta ninguna alerta
    if [ "$total_alertas" -eq 0 ]; then
        registrar_falla "no se encontró ninguna alerta"
    fi

    echo "Alertas: $total_alertas. Fallas: $errores"

    # Si todo está bien sera 0 y 1 si hubo falla
    if [ "$errores" -eq 0 ]; then
        exit 0
    else
        exit 1
    fi

}

main "$@"
