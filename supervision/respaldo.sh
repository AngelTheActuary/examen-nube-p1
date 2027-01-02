#!/bin/bash
# Autor: Omega
# Fecha: 2027-01-02
# Proposito: respaldar Grafana, Alertmanager, el enrutador y el inventario, y conservar los 5 mas recientes

set -euo pipefail
# Todo lo que se cree aqui solo lo puede leer root
umask 077

volumenes=/var/lib/docker/volumes
destino=/var/lib/tienda/respaldos
metricas=/var/lib/tienda/metricas
conservar=5

mkdir -p "$destino"
trabajo=$(mktemp -d "$destino/.armando.XXXXXX")
trap 'rm -rf "$trabajo"' EXIT

# Copia una base SQLite en uso sin detener el servicio; "cp" podria copiarla a media escritura
copiar_base() {
    python3 - "$1" "$2" <<'PYTHON'
import sqlite3, sys
origen = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True, timeout=30)
copia = sqlite3.connect(sys.argv[2])
origen.backup(copia)
if copia.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
    sys.exit(f"ERROR, la copia de {sys.argv[1]} esta danada")
PYTHON
    # Mismo dueno y permisos que el original, para que el contenedor la pueda usar al restaurar
    chown --reference="$1" "$2"
    chmod --reference="$1" "$2"
}

# 1. REUNIR LOS DATOS, con una carpeta por volumen
mkdir "$trabajo"/{graf-datos,enr-datos,inv-datos,alert-datos}
copiar_base "$volumenes/tienda_graf-datos/_data/grafana.db" "$trabajo/graf-datos/grafana.db"
copiar_base "$volumenes/tienda_enr-datos/_data/enrutador.db" "$trabajo/enr-datos/enrutador.db"
copiar_base "$volumenes/tienda_inv-datos/_data/inventario.db" "$trabajo/inv-datos/inventario.db"
# Alertmanager usa archivos comunes: silencios y avisos ya enviados
cp -a "$volumenes/tienda_alert-datos/_data/." "$trabajo/alert-datos/"

# 2. EMPAQUETAR: el nombre definitivo aparece solo cuando el archivo esta completo
nombre="tienda-$(date -u +%Y%m%dT%H%M%SZ).tar.gz"
tar --numeric-owner -czf "$trabajo/$nombre" -C "$trabajo" graf-datos enr-datos inv-datos alert-datos
tar -tzf "$trabajo/$nombre" >/dev/null
mv "$trabajo/$nombre" "$destino/$nombre"

# 3. EN LA NUBE, SUBIR UNA COPIA con la identidad de la maquina, sin llaves guardadas
if [ "$(cloud-id)" = gce ]; then
    datos_gce=http://metadata.google.internal/computeMetadata/v1
    proyecto=$(curl -fsS -H 'Metadata-Flavor: Google' "$datos_gce/project/project-id")
    permiso=$(curl -fsS -H 'Metadata-Flavor: Google' "$datos_gce/instance/service-accounts/default/token" | jq -r .access_token)
    curl -fsS -o /dev/null --retry 3 --max-time 120 -X POST \
        -H @<(echo "Authorization: Bearer $permiso") -H 'Content-Type: application/gzip' \
        --data-binary "@$destino/$nombre" \
        "https://storage.googleapis.com/upload/storage/v1/b/$proyecto-respaldos/o?uploadType=media&name=$nombre"
fi

# 4. CONSERVAR LOS MAS RECIENTES: la fecha va en el nombre, asi que el orden alfabetico es el cronologico
find "$destino" -maxdepth 1 -name 'tienda-*.tar.gz' | sort -r | tail -n "+$((conservar + 1))" | xargs -r rm --

# 5. METRICAS, al final: solo un respaldo completo cuenta como exito
bytes=$(stat -c %s "$destino/$nombre")
temporal=$(mktemp "$metricas/.respaldo.XXXXXX")
cat > "$temporal" <<METRICAS
# TYPE tienda_respaldo_ultimo_exito_timestamp_seconds gauge
tienda_respaldo_ultimo_exito_timestamp_seconds $(date +%s)
# TYPE tienda_respaldo_bytes gauge
tienda_respaldo_bytes $bytes
METRICAS
chmod 0644 "$temporal"
mv "$temporal" "$metricas/respaldo.prom"

echo "respaldo listo: $nombre, $bytes bytes"
