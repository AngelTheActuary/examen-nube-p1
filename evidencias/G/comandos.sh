# Autor: Omega
# Fecha: 2026-12-15
# Propósito: Comandos de desmontaje del examen en el orden real en que se ejecutaron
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


# 4. Reabrir el proyecto para completar G1.1, G1.3 y G1.4 (se había cerrado antes de tiempo)
gcloud projects undelete examen-p1-omega1215
gcloud billing projects link examen-p1-omega1215 --billing-account=015F12-C085F7-F7592F
terraform -chdir=infra/terraform state list
gcloud storage rm -r --all-versions gs://examen-p1-omega1215-tfstate
# (listados guardados en evidencias/G/gcp.txt)
gcloud config configurations activate default
gcloud projects delete examen-p1-omega1215 --quiet
gcloud config configurations delete examen auditor --quiet

# 5. AWS
export AWS_PROFILE=examen
aws ecr delete-repository --repository-name tienda/catalogo --force --region us-east-2
aws ecr delete-repository --repository-name tienda/web --force --region us-east-2
aws iam delete-role-policy --role-name rol-github-ecr --policy-name permisos-ecr
aws iam delete-role --role-name rol-github-ecr
aws iam delete-open-id-connect-provider --open-id-connect-provider-arn arn:aws:iam::631846498703:oidc-provider/token.actions.githubusercontent.com
aws budgets delete-budget --account-id 631846498703 --budget-name examen-p1
# (listados guardados en evidencias/G/aws.txt)

# 6. Local y comprobación final (antes del logout)
docker compose down -v --rmi local
docker volume rm tienda_prom-datos
docker rmi tienda-receptor:latest
./comprobar-limpieza.sh
aws logout --profile examen
rm -f infra/terraform/terraform.tfvars .env
rm -rf infra/terraform/.terraform
