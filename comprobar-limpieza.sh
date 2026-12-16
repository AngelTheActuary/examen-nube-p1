#!/usr/bin/env bash
# Comprueba que el proyecto del examen no tenga recursos vivos
# Uso: ./comprobar-limpieza.sh   (correr ANTES de cerrar el proyecto)
set -uo pipefail
P=examen-p1-omega1215
pendientes=0

revisar() {   # $1 = nombre, resto = comando que lista recursos
  local nombre="$1"; shift
  local salida; salida="$("$@" 2>/dev/null)"
  if [ -z "$salida" ]; then
    echo "OK     $nombre: 0"
  else
    echo "QUEDA  $nombre:"; echo "$salida" | sed 's/^/         /'
    pendientes=$((pendientes+1))
  fi
}

echo "== Limpieza de $P, $(date)"
revisar "VMs"              gcloud compute instances list         --project $P --format="value(name)"
revisar "Discos"           gcloud compute disks list             --project $P --format="value(name)"
revisar "IPs reservadas"   gcloud compute addresses list         --project $P --format="value(name)"
revisar "Firewalls"        gcloud compute firewall-rules list    --project $P --format="value(name)" --filter="network~red-examen"
revisar "Redes propias"    gcloud compute networks list          --project $P --format="value(name)" --filter="name!=default"
revisar "Snapshots"        gcloud compute snapshots list         --project $P --format="value(name)"
revisar "Alertas"          gcloud monitoring policies list       --project $P --format="value(displayName)"
revisar "Canales"          gcloud beta monitoring channels list  --project $P --format="value(displayName)"
revisar "Cuentas servicio" gcloud iam service-accounts list      --project $P --format="value(email)" --filter="email~^sa-"

echo "== Pendientes: $pendientes"
[ "$pendientes" -eq 0 ]
