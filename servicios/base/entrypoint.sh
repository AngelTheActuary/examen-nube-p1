#!/bin/sh
# Autor: Omega
# Fecha: 2026-12-30
# Propósito: Es para revisar las variables y dependencias antes de entregar el control de servicio

# set  -eu va a hacer que el script se detenga si algún comando llega a fallar o se usa una variable no definida
set -eu

# Aquí se validan que existan las variables de entorno 
lista_variables="${VARIABLES_REQUERIDAS:-}"

# Se recorre cada nombre de variable separado por espacios
for nombre in $lista_variables; do
        # Se busca el valor de la variable y pongo || true para evitar que set -e mate el script en caso de que no exista
        valor="$(printenv "$nombre" || true)"

        # Si el valor llega a estar vacío saldrá con  código 64 que es el error de uso y configuración
        if [ -z "$valor" ]; then
                echo "Error:, falta una variable que es obligatoria: $nombre" >&2
                exit 64
        fi
done

# Cuando responde un servicio externo
if [ -n "${ESPERAR_A:-}" ]; then
        # se separa el host y el puerto usando el post y el puerto host:puerto
        case "$ESPERAR_A" in *:*)
                host="${ESPERAR_A%:*}"
                puerto="${ESPERAR_A##*:}"
                ;;
                                *)
                echo "Error: ESPERAR_A debe tener el formato host:puerto ($ESPERAR_A)" >&2
                exit 64
                ;;
        esac

        # Aquí checho que ninguno de los dos se haya quedaddo vacío 
        if [ -z "$host" ] || [ -z "$puerto" ]; then
                echo "Error: El host o el puerto vacío en ESPERAR_A ($ESPERAR_A)" >&2
                exit 64
        fi

        # Que el puerto sean solo números y esté en un intervalo permitifdo
        case "$puerto" in
                *[!0-9]*)
                        echo "Error: El puerto en ESPERAR_A debe ser númerico ($puerto)" >&2
                        exit 64
                        ;;
        esac
        if [ "$puerto" -lt 1 ] || [ "$puerto" -gt 65535 ]; then
                echo "Error: EL puerto debe estar en un rango entre 1 y 65535 ($puerto)" >&2
                exit 64
        fi

        # Tiempo máximo de espera en segundos
        tiempo_maximo="${ESPERA_MAX:-30}"

        # Se checa que el tiempo máximo sea un número entero y mayor a 0
        case "$tiempo_maximo" in
                *[!0-9]*|"")
                        echo "Error: ESPERA_MAX debe ser número entero positivo ($tiempo_maximo)" >&2
                        exit 64
                        ;;
        esac
        if [ "$tiempo_maximo" -lt 1 ]; then
                echo "Error: ESPERA_MAX debe ser mayor a 0 ($tiempo_maximo)" >&2
                exit 64
        fi

        # Calculamos la hora exacta
        hora_actual="$(date +%s)"
        limite=$((hora_actual + tiempo_maximo))

        # Se intenta conectar en un ciclo hats que el piuerto responda
        # nc -z va a revisar si el puerto está abierto y -w 1 solo va a esperar máximo 1 segundo
        while ! nc -z -w 1 "$host" "$puerto" 2>/dev/null; do
                # Aquí se vuelve a consultar la hora actual
                ahora="$(date +%s)"
                if [ "$ahora" -ge "$limite" ]; then
                        echo "Error: No responde la dependencia: $ESPERAR_A" >&2
                        exit 69
                fi

                #espera 1 segundo antes de que haga otro intento (esto lo entendía que es para que no se sature la CPU"
                sleep 1
        done
fi

# Aquóí se imprime un log en formato JSON que va a incluír los datos del servicio
nombre_servicio="${SERVICIO:-desconocido}"
version_servicio="${VERSION:-desconocida}"
revision_servicio="${REVISION:-desconocida}"

# Aquí se va a imprimir en formato JSON y quede regostrada en los logs de arranque
printf '{"servicio":"%s", "version":"%s", "revision":"%s"}\n' \
        "$nombre_servicio" "$version_servicio" "$revision_servicio"

exec "$@"
