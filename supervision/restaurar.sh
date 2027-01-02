#!/bin/bash
# Autor: Omega
# Fecha: 2027-01-02
# Proposito: recuperar el respaldo mas reciente
# Uso: restaurar.sh             apaga la tienda, reemplaza los datos y la enciende
#      restaurar.sh --al-nacer  solo actua si la maquina no tiene datos; no enciende nada

set -euo pipefail
umask 077

modo="${1:-normal}"
volumenes=/var/lib/docker/volumes
respaldos=/var/lib/tienda/respaldos
secretos=/var/lib/tienda/secretos

# El mismo entorno con el que tienda.service llama a Compose
cd /opt/tienda
export COMPOSE_FILE=compose.yaml:compose.prod.yaml COMPOSE_PROFILES=monitoreo
if [ -f /etc/tienda/puertos.env ]; then
    set -a
    . /etc/tienda/puertos.env
    set +a
fi

# Un disco que sobrevivio tiene datos mas nuevos que cualquier respaldo: no se toca
if [ "$modo" = --al-nacer ]; then
    for base in graf-datos/_data/grafana.db enr-datos/_data/enrutador.db inv-datos/_data/inventario.db; do
        if [ -e "$volumenes/tienda_$base" ]; then
            echo "restaurar: esta maquina ya tiene datos, no hago nada"
            exit 0
        fi
    done
fi

mkdir -p "$respaldos"
trabajo=$(mktemp -d "$respaldos/.restaurando.XXXXXX")
trap 'rm -rf "$trabajo"' EXIT

# 1. BUSCAR EL MAS RECIENTE: primero en la maquina y, si no hay, en el bucket
archivo=$(find "$respaldos" -maxdepth 1 -name 'tienda-*.tar.gz' | sort | tail -n 1)
if [ -z "$archivo" ] && [ "$(cloud-id)" = gce ]; then
    datos_gce=http://metadata.google.internal/computeMetadata/v1
    proyecto=$(curl -fsS -H 'Metadata-Flavor: Google' "$datos_gce/project/project-id")
    permiso=$(curl -fsS -H 'Metadata-Flavor: Google' "$datos_gce/instance/service-accounts/default/token" | jq -r .access_token)
    bucket="https://storage.googleapis.com/storage/v1/b/$proyecto-respaldos/o"
    pagina=
    nombre=
    # Google entrega la lista por paginas y en orden alfabetico: el ultimo nombre es el mas nuevo
    while :; do
        lista=$(curl -fsS -H @<(echo "Authorization: Bearer $permiso") "$bucket?prefix=tienda-&fields=items(name),nextPageToken&pageToken=$pagina")
        ultimo=$(jq -r '.items[-1].name // empty' <<< "$lista")
        nombre="${ultimo:-$nombre}"
        pagina=$(jq -r '.nextPageToken // empty | @uri' <<< "$lista")
        [ -n "$pagina" ] || break
    done
    if [ -n "$nombre" ]; then
        archivo="$trabajo/$nombre"
        curl -fsS --retry 3 --max-time 300 -o "$archivo" -H @<(echo "Authorization: Bearer $permiso") "$bucket/$nombre?alt=media"
    fi
fi
if [ -z "$archivo" ]; then
    echo "restaurar: no existe ningun respaldo"
    [ "$modo" = --al-nacer ] && exit 0
    exit 1
fi

# 2. REVISAR ANTES DE TOCAR: si el respaldo esta danado, los datos actuales siguen intactos
mkdir "$trabajo/datos"
tar --numeric-owner -xpzf "$archivo" -C "$trabajo/datos"
python3 - "$trabajo"/datos/*/*.db <<'PYTHON'
import sqlite3, sys
for ruta in sys.argv[1:]:
    if sqlite3.connect(ruta).execute("PRAGMA integrity_check").fetchone()[0] != "ok":
        sys.exit(f"ERROR, respaldo danado: {ruta}")
PYTHON

# 3. REEMPLAZAR con la tienda apagada; pase lo que pase, se vuelve a encender
if [ "$modo" != --al-nacer ]; then
    trap 'rm -rf "$trabajo"; systemctl start tienda.service' EXIT
    systemctl stop tienda.service
fi
# Compose crea los volumenes que falten, con su dueno correcto, sin encender nada
docker compose create --quiet-pull
for volumen in graf-datos enr-datos inv-datos alert-datos; do
    lugar="$volumenes/tienda_$volumen/_data"
    # Un diario viejo de SQLite no debe aplicarse a la base recuperada
    rm -f "$lugar"/*.db-journal "$lugar"/*.db-wal "$lugar"/*.db-shm
    # Copia el contenido, no la carpeta, para no cambiar los permisos del volumen
    find "$trabajo/datos/$volumen" -mindepth 1 -maxdepth 1 -exec cp -a -t "$lugar" {} +
done

# 4. La base trae la contrasena vieja de Grafana: se cambia por la de esta maquina
docker compose run --rm --no-deps -T --entrypoint grafana grafana \
    cli --homepath /usr/share/grafana admin reset-admin-password --password-from-stdin \
    < "$secretos/grafana_admin" >/dev/null

echo "restaurado: $(basename "$archivo")"
