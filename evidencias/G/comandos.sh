## DESMOMTAJE DE LA TIENDA DEL EXAMEN PARTE 1.

## Proyecto: examen-p1-omega1215 | zona: us-central

set -euo pipefail
cd ~/examen-nube-p1

# QUitar la protección de la red y apagar el workflow de deriva

sed -i '13,15d' infra/terraform/red.tf
terraform -chdir=infra/terraform validate
git add infra/terraform/red.tf
git commit -m "G: quitar el prevent_destroy en la red antes de desmontar"
git push
gh workflow disable deriva.yml

# 1. REvisar y destrUir la infraestructura usando Terraform

terraform -chdir=infra/terraform plan -destroy -out=g.tfplan
terraform -chdir=infra/terraform apply g.tfplan

# 2. Comprobar que no quedó nada (ANTES de cerrar el proyecto o salir de AWS)

./comprobar-limpieza.sh

# 2b. La comprobación encontró dos cuentas de servicio creadas a mano. No tenían llaves.
P=examen-p1-omega1215
for sa in sa-ci-plan sa-auditor; do
  gcloud iam service-accounts delete $sa@$P.iam.gserviceaccount.com --project $P --quiet
done
gcloud iam workload-identity-pools delete github --location=global --project $P --quiet
./comprobar-limpieza.sh

# 2c. Borrar el presupuesto del examen (vive en la cuenta de facturación, no en el proyecto)
BA="$(gcloud billing projects describe examen-p1-omega1215 --format='value(billingAccountName)' | cut -d/ -f2)"
gcloud billing budgets delete 59a273db-7d26-4736-b7a5-49578bcbc5a4 --billing-account="$BA" --quiet

# 3. Cerrar el proyecto de GC

gcloud projects delete examen-p1-omega1215 --quiet

