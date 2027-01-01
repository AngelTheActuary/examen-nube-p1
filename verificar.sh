#!/usr/bin/env bash
# Autor: Omega
# Fecha: 2026-12-26
# Propósito: Este archivo y código lo haré para revisar las configuraciones antes de cada commit
set -euo pipefail

# Para movernos a la carpeta donde está este script
cd "$(dirname "$0")"

errores=0
carpeta_tf="infra/terraform"
registro="$(mktemp)"
# Borramos el archivo temporal al terminar el script
trap 'rm -f "$registro"' EXIT

# 1. Revisar sintaxis de Docker Compose
if docker compose config -q >"$registro" 2>&1; then
    echo "OK: compose config"
else
    echo "FALLA: compose config"
    tail -n 15 "$registro"
    errores=$((errores + 1))
fi

# 2. Revisar configuración principal de Prometheus
if docker compose run --rm --no-deps -T --entrypoint promtool prometheus check config /etc/prometheus/prometheus.yml >"$registro" 2>&1; then
    echo "OK: promtool check config"
else
    echo "FALLA: promtool check config"
    tail -n 15 "$registro"
    errores=$((errores + 1))
fi

# 3. Revisar sintaxis de las reglas de alerta de Prometheus
if docker compose run --rm --no-deps -T --entrypoint sh prometheus -c 'promtool check rules /etc/prometheus/reglas/*.yml' >"$registro" 2>&1; then
    echo "OK: promtool check rules"
else
    echo "FALLA: promtool check rules"
    tail -n 15 "$registro"
    errores=$((errores + 1))
fi

# 4. Ejecutar las pruebas unitarias de las reglas de Prometheus
if docker compose run --rm --no-deps -T --entrypoint sh prometheus -c 'promtool test rules /etc/prometheus/pruebas/*.yml' >"$registro" 2>&1; then
    echo "OK: promtool test rules"
else
    echo "FALLA: promtool test rules"
    tail -n 15 "$registro"
    errores=$((errores + 1))
fi

# 5. Revisar configuración de Alertmanager
if docker compose run --rm --no-deps -T --entrypoint amtool alertmanager check-config /etc/alertmanager/alertmanager.yml >"$registro" 2>&1; then
    echo "OK: amtool check-config"
else
    echo "FALLA: amtool check-config"
    tail -n 15 "$registro"
    errores=$((errores + 1))
fi

# 6. Revisar formato de los archivos de Terraform
if terraform -chdir="$carpeta_tf" fmt -check -recursive >"$registro" 2>&1; then
    echo "OK: terraform fmt"
else
    echo "FALLA: terraform fmt"
    tail -n 15 "$registro"
    errores=$((errores + 1))
fi

# 7. Inicializar Terraform sin backend remoto
if terraform -chdir="$carpeta_tf" init -backend=false -input=false >"$registro" 2>&1; then
    echo "OK: terraform init"
else
    echo "FALLA: terraform init"
    tail -n 15 "$registro"
    errores=$((errores + 1))
fi

# 8. Validar sintaxis y referencias de Terraform
if terraform -chdir="$carpeta_tf" validate >"$registro" 2>&1; then
    echo "OK: terraform validate"
else
    echo "FALLA: terraform validate"
    tail -n 15 "$registro"
    errores=$((errores + 1))
fi

# 9. Revisar que cada alerta tenga sus enlaces y su procedimiento
if ./revisar-alertas.sh >"$registro" 2>&1; then
    echo "OK: revisar-alertas"
else
    echo "FALLA: revisar-alertas"
    tail -n 15 "$registro"
    errores=$((errores + 1))
fi

# Resumen final y código de salida
echo "Fallas: $errores"

if [ "$errores" -eq 0 ]; then
    exit 0
else
    exit 1
fi
