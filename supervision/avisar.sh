#!/bin/bash
#Autor: Omega
#Fecha: 2027-01-01
#Propóristo: enviar avisos al enrutador local desde systemd o los scrits de seupervision

set -euo pipefail

# Validaciónn de los datos obligatorios
if [ "$#" -lt 3 ]; then
    echo "$0 CANAL NOMBRE firing | resolved [Sevetidad]" >&2
    exit 1
fi

canal_origen="$1"
nombre_unidad="$2"
estado_alerta="$3"
nivel_severidad="${4:-critica}"

# Revusar el estado
case "$estado_alerta" in
  firing|resolved)
    ;;
  *)
    echo "ERROR, el estado debe ser FIRING o RESOLVED, llegada: $estado_alerta">&2
    exit 1
    ;;
esac

huella_alerta="${canal_origen}-${nombre_unidad}"

cuerpo_json=$(jq -cn \
  --arg huella "$huella_alerta" \
  --arg nombre "$nombre_unidad" \
  --arg estado "$estado_alerta" \
  --arg severidad "$nivel_severidad" \
  '{
    alerts: [
      {
        status: $estado,
        fingerprint: $huella,
        labels: {
          alertname: $nombre,
          severidad: $severidad
        }
      }
    ]
  }')

url_base="${ENRUTADOR_URL:-http://127.0.0.1:9000}"
url_destino="${url_base}/alerta?canal=${canal_origen}"

# AQUÍ PONGO UN LÍMITE
max_intentos=11
espera_seg=5
limite_seg=60
inicio_seg=$(date +%s)
ultimo_codigo=1

for ((intento = 1; intento <= max_intentos; intento++)); do
    if curl -fsS -o /dev/null --max-time 5 \
        -H "Content-Type: application/json" \
        -d "$cuerpo_json" \
        "$url_destino"; then
        echo "SE ENVIÓ EL AVISO / CANAL: $canal_origen / NOMBRE: $nombre_unidad / ESTADO: $estado_alerta"
        exit 0
    else
        ultimo_codigo=$?
    fi

    transcurrido=$(( $(date +%s) - inicio_seg ))
    if (( intento == max_intentos || transcurrido >= limite_seg )); then
        break
    fi

    restante=$(( limite_seg - transcurrido ))
  if (( restante < espera_seg )); then
    sleep "$restante"
  else
    sleep "$espera_seg"
  fi
done

echo "ERROR, no se pudó enviar el aviso en el ${intento} intento (código curl: ${ultimo_codigo})" >&2
exit "$ultimo_codigo"
