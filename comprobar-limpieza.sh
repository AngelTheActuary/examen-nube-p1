#!/usr/bin/env bash
# Cuenta los recursos del examen que quedan en Google Cloud, AWS y Docker
# Uso: AWS_PROFILE=examen ./comprobar-limpieza.sh  (antes del aws logout)
set -uo pipefail
P=examen-p1-omega1215; R=us-east-2; total=0

contar() {   # $1 = tipo, resto = comando que lista un recurso por línea
  local tipo="$1"; shift
  local n; n="$("$@" 2>/dev/null | grep -c .)"
  printf '%-28s %s\n' "$tipo" "$n"; total=$((total+n))
}

echo "== Comprobación de limpieza, $(date)"
echo "-- Google Cloud ($P)"
contar "proyecto activo"            sh -c "gcloud projects describe $P --format='value(lifecycleState)' | grep -x ACTIVE"
contar "bucket de estado"           sh -c "gcloud storage ls 2>/dev/null | grep -- '$P-tfstate'"
contar "presupuesto examen-p1"      sh -c "gcloud billing budgets list --billing-account=015F12-C085F7-F7592F --format='value(displayName)' | grep -x examen-p1"
contar "configuraciones gcloud"     sh -c "gcloud config configurations list --format='value(name)' | grep -xE 'examen|auditor'"
echo "-- AWS ($R)"
contar "repositorios ECR"           aws ecr describe-repositories --region $R --query 'repositories[].repositoryName' --output text
contar "roles rol-github*"          aws iam list-roles --query 'Roles[?starts_with(RoleName,`rol-github`)].RoleName' --output text
contar "proveedores OIDC"           aws iam list-open-id-connect-providers --query 'OpenIDConnectProviderList[].Arn' --output text
contar "presupuesto examen-p1"      sh -c "aws budgets describe-budgets --account-id 631846498703 --query 'Budgets[].BudgetName' --output text | tr '\t' '\n' | grep -x examen-p1"
echo "-- Docker"
contar "contenedores tienda"        docker ps -aq --filter label=com.docker.compose.project=tienda
contar "volúmenes tienda"           docker volume ls -q --filter label=com.docker.compose.project=tienda
contar "imágenes locales tienda"    docker images -q --filter reference='tienda*'

echo "== Total de restos: $total"
[ "$total" -eq 0 ]
