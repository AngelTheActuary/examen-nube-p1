# Autor: Omega
# Fecha: 2026-12-14
# Propósito: Comandos del bloque C para preparar Google Cloud desde la terminal
#!/usr/bin/env bash
# Bloque C, comandos en orden
set -euo pipefail
# C1
CUENTA="$(gcloud auth list --format='value(account)' --limit=1)"
gcloud config configurations create examen
gcloud config set account "$CUENTA"
set -euo pipefail
# C2
PROYECTO=examen-p1-omega1215
gcloud projects create "$PROYECTO" --name="examen p1 omega"
gcloud config set project "$PROYECTO"
gcloud config set compute/region us-central1
gcloud config set compute/zone us-central1-a
FACTURACION="$(gcloud billing accounts list --filter=open=true --format='value(name)' --limit=1)"
gcloud billing projects link "$PROYECTO" --billing-account="$FACTURACION"
gcloud services enable compute.googleapis.com iam.googleapis.com cloudresourcemanager.googleapis.com storage.googleapis.com monitoring.googleapis.com billingbudgets.googleapis.com
set -euo pipefail
# C3
B="gs://$(gcloud config get project)-tfstate"
gcloud storage buckets create "$B" --location=us-central1 --uniform-bucket-level-access --public-access-prevention
gcloud storage buckets update "$B" --versioning --update-labels=examen=p1
# C4
gcloud compute networks create red-examen --subnet-mode=custom
set -euo pipefail
# C5
FACTURACION="$(gcloud billing accounts list --filter=open=true --format='value(name)' --limit=1)"
gcloud billing budgets create --billing-account="$FACTURACION" \
  --display-name=examen-p1 \
  --budget-amount=100MXN \
  --filter-projects="projects/$(gcloud config get project)" \
  --threshold-rule=percent=0.50 \
  --threshold-rule=percent=0.90 \
  --threshold-rule=percent=1.00
set -euo pipefail
# C6
P="$(gcloud config get project)"
SA="sa-auditor@${P}.iam.gserviceaccount.com"
gcloud services enable iamcredentials.googleapis.com
gcloud iam service-accounts create sa-auditor --display-name="Auditor solo lectura"
gcloud projects add-iam-policy-binding "$P" --member="serviceAccount:$SA" --role=roles/viewer --condition=None
gcloud iam service-accounts add-iam-policy-binding "$SA" --member="user:$(gcloud config get account)" --role=roles/iam.serviceAccountTokenCreator
gcloud config configurations create auditor --no-activate
gcloud config set account "$(gcloud config get account)" --configuration=auditor
gcloud config set project "$P" --configuration=auditor
gcloud config set compute/region us-central1 --configuration=auditor
gcloud config set compute/zone us-central1-a --configuration=auditor
gcloud config set auth/impersonate_service_account "$SA" --configuration=auditor
set -euo pipefail
# C6 (reintento: la cuenta de servicio tardo en propagarse)
P="$(gcloud config get project)"
SA="sa-auditor@${P}.iam.gserviceaccount.com"
sleep 30
gcloud projects add-iam-policy-binding "$P" --member="serviceAccount:$SA" --role=roles/viewer --condition=None --format=none
gcloud iam service-accounts add-iam-policy-binding "$SA" --member="user:$(gcloud config get account)" --role=roles/iam.serviceAccountTokenCreator --format=none
gcloud config configurations create auditor --no-activate
gcloud config set account "$(gcloud config get account)" --configuration=auditor
gcloud config set project "$P" --configuration=auditor
gcloud config set compute/region us-central1 --configuration=auditor
gcloud config set compute/zone us-central1-a --configuration=auditor
gcloud config set auth/impersonate_service_account "$SA" --configuration=auditor
# C6 prueba: leer funciona, escribir falla
gcloud config configurations describe auditor
gcloud compute networks list --configuration=auditor
gcloud compute networks create red-prohibida --subnet-mode=custom --configuration=auditor
set -euo pipefail
# C7
B="gs://$(gcloud config get project)-tfstate"
gcloud storage buckets update "$B" --lifecycle-file=infra/gcp/ciclo-estado.json
