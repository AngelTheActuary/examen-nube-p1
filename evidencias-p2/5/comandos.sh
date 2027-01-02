#!/bin/bash

# PREPARARA EL PROYECTO DE GOOGLE CLOUD

set -euo pipefail

# CONGURACIÓN
proyecto="examen-p2-afvs"
nombre_proyecto="examen p2 afvs"
proyecto_anterior="examen-p2-omega0101"
nombre_config="examen"
region="us-central1"
zona="us-central1-a"

nombre_presupuesto="examen-p2"
monto_presupuesto="100MXN"

bucket_estado="gs://${proyecto}-tfstate"
repo="$HOME/examen-nube-p1"
archivo_ciclo="$repo/infra/gcp/ciclo-estado.json"

red_default="default"
red_nueva="red-examen"

# APIs para VMs, IAM, Storage, monitoreo y presupuestp

apis=(
    "compute.googleapis.com"
    "iam.googleapis.com"
    "cloudresourcemanager.googleapis.com"
    "storage.googleapis.com"
    "monitoring.googleapis.com"
    "billingbudgets.googleapis.com"
)

# HERRAMIENTAS, rutas y cuentas

herramientas=(gcloud grep wc)
for cmd in "${herramientas[@]}"; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
        echo "Falta el comando '$cmd' y hay que instalarlo para comtinuar"
        exit 1
    fi
done

if [ ! -d "$repo" ]; then
    echo "ERROR no está el repositorio en '$repo'"
    exit 1
fi

if [ ! -f "$archivo_ciclo" ]; then
    echo "ERROR, no se ewncontró el archivo de ciclo de vida '$archivo_ciclo'"
    exit 1
fi

cuenta="$(gcloud config get account --configuration=default 2>/dev/null)"
if [ -z "$cuenta" ] || [ "$cuenta" = "(unset)" ]; then
    echo "EROR, no hay una cuneta activa en google cloud, debes ejecutart gcloud auth login primero"
    exit 1
fi

# Verificar la existencia del proyecto
if gcloud projects describe "$proyecto_anterior" >/dev/null 2>&1; then
    echo "Ya existe el proyecto: $proyecto_anterior y no se puede continaur así, deberáß"
    exit 1
fi

# CONFIGURACIÓN

echo "pREPARANDO LA configuración de $nombre_config y el proyecto $proyecto"

if gcloud config configurations describe "$nombre_config" >/dev/null 2>&1; then
    echo "La configyración $nombre_config ya existe"
    gcloud config configurations activate "$nombre_config"
else
    echo "Se está creando la configyuración $nombre_config"
    gcloud config configurations create "$nombre_config"
fi

gcloud config set account "$cuenta"

if gcloud projects describe "$proyecto" >/dev/null 2>&1; then
    echo "El proyecto $proyecto YA EXISTE"
else
    echo "Se está creando el priyetco $proyecto"
    gcloud projects create "$proyecto" --name="$nombre_proyecto"
fi

gcloud config set project "$proyecto"
gcloud config set compute/region "$region"
gcloud config set compute/zone "$zona"

# FACTURACIÓN Y HABILITACIÓN DE APIs

# Para buscar la primera cuenta de facturación
if ! facturacion=$(gcloud billing accounts list --filter="open=true" --format="value(name)" --limit=1); then
    echo "NO SE PUEDEN CONSULTAR LAS CUENTAS DE FACYTURACIÓN"
    exit 1
fi

if [ -z "$facturacion" ]; then
    echo "NO HAY CUENTAS DE FACTURACIÓN ABIERTAS"
    exit 1
fi

gcloud billing projects link "$proyecto" --billing-account="$facturacion" --format=none
echo "ESTA ;LA CUENTA DE FACTURACIÓN QUE SI ESTÁ ABIERTA Y VINCULADQA AL PROYECTO"
gcloud services enable "${apis[@]}"

echo "DESCANSO DE 30s para la preparación de las APIS en CLOUD"
sleep 30

# PRESUPUESTO

echo "PRESUPUESTO: $nombre_presupuesto en revisión"

if ! presupuestos_actuales=$(gcloud billing budgets list --billing-account="$facturacion" --format="value(displayName)"); then
    echo "NO SE PUEDEN CONSUTAR LA LISTA DE PRESYUPUESTOS"
    exit 1
fi

if printf '%s\n' "$presupuestos_actuales" | grep -qx "$nombre_presupuesto"; then
    echo "YA EXISTE el presupuesto $nombre_presupuesto"
else
    echo "SE está creando el presupuesto '$nombre_presupuesto' por $monto_presupuesto..."
    gcloud billing budgets create \
        --billing-account="$facturacion" \
        --display-name="$nombre_presupuesto" \
        --budget-amount="$monto_presupuesto" \
        --filter-projects="projects/$proyecto" \
        --threshold-rule=percent=0.50 \
        --threshold-rule=percent=0.90 \
        --threshold-rule=percent=1.00
fi

# BUCKET del estado Terraform
echo "ESTOY configurando el bucket del estado terraform: $bucket_estado"

if gcloud storage buckets describe "$bucket_estado" >/dev/null 2>&1; then
    echo "YA EXISTE el BUCKET: $bucket_estado"
else
    echo "ESTOY creando el bucket: $bucket_estado en la región: $region"
    gcloud storage buckets create "$bucket_estado" \
        --location="$region" \
        --uniform-bucket-level-access \
        --public-access-prevention
fi

echo "ACTIVASIÓN de version yt etqiqueta"
gcloud storage buckets update "$bucket_estado" \
    --versioning \
    --update-labels=examen=p2

echo "Política del ciclo de vidaq"
gcloud storage buckets update "$bucket_estado" \
    --lifecycle-file="$archivo_ciclo"

# CREANCION DE red NUEVA

echo "OMETEOTL está borrando la red $red_default y está creando la $red_nueva"

if ! reglas_default=$(gcloud compute firewall-rules list --filter="network~/${red_default}\$" --format="value(name)"); then
    echo "HUBO RPOF=BLEMAS AL ESTABLECER LAS REGLAS DEL FIREWALL $red_default"
    exit 1
fi

if [ -n "$reglas_default" ]; then
    while IFS= read -r regla; do
        if [ -n "$regla" ]; then
            echo "Se eliminó la regla del firewall $regla"
            gcloud compute firewall-rules delete "$regla" --quiet
        fi
    done <<< "$reglas_default"
else
    echo "NO HAY REGLAS DE FIREWALL ASOCIADAS A LA RED '$red_default'"
fi

if gcloud compute networks describe "$red_default" >/dev/null 2>&1; then
    echo "Se eliminó la red $red_default"
    gcloud compute networks delete "$red_default" --quiet
else
    echo "La red $red_default no existe"
fi

if gcloud compute networks describe "$red_nueva" >/dev/null 2>&1; then
    echo "La red $red_nueva ya EXIUSTE"
else
    echo "CREANDO LA RED: $red_nueva"
    gcloud compute networks create "$red_nueva" --subnet-mode=custom
fi

# Acordes de Rquiel (COMPROBACIÓN FINAL)

echo -e "\t\t+++++++++++++++++ COMPROBACIÓN +++++++++++++++++"

gcloud config configurations list \
    --format='table(name,is_active,properties.core.project,properties.compute.zone)'

gcloud compute networks list \
    --format='table(name,subnet_mode)'

if ! reglas_activas=$(gcloud compute firewall-rules list --format="value(name)"); then
    echo "NO SE PUEDEN CONSULTAR LAS REGLAS DEL FIREWALL"
    exit 1
fi

if [ -z "$reglas_activas" ]; then
    total_reglas=0
else
    total_reglas=$(printf '%s\n' "$reglas_activas" | wc -l)
fi
echo "reglas de firewall: $total_reglas"

gcloud storage buckets describe "$bucket_estado" \
    --format='yaml(location,uniform_bucket_level_access,public_access_prevention,versioning_enabled,labels)'

echo "Terminamos"

# 5.3: ENTRAR POR EL TUNEL DE IAP (Terraform creo la maquina)
gcloud services enable iap.googleapis.com
gcloud compute ssh vm-tienda --zone us-central1-a --tunnel-through-iap

# 5.4: IMAGEN PROPIA, con la maquina detenida
gcloud compute instances stop vm-tienda --zone us-central1-a
gcloud compute images create tienda-base-v1 \
  --family=tienda-base \
  --source-disk=vm-tienda \
  --source-disk-zone=us-central1-a \
  --storage-location=us-central1 \
  --labels=examen=p2,version=5458a9f
gcloud compute images describe tienda-base-v1

# 5.5: REVISAR EL GRUPO (Terraform lo creo)
gcloud compute instance-groups managed list-instances grupo-tienda --zone us-central1-a
gcloud compute instance-groups managed describe grupo-tienda --zone us-central1-a
gcloud compute health-checks describe salud-tienda
gcloud compute firewall-rules list
gcloud compute operations list --zones=us-central1-a --filter='operationType~repair'
