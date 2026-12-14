# Autor: Omega
# Fecha: 2026-14-12
# Propósito: Verificar sintaxis de Docker Compose y formato de archivos Terraform con reporte OK/FALLA

set -euo pipefail

FALLAS=0

revisar() {
	local nombre="$1"
	shift

	if "$@" >/dev/null 2>&1; then
		echo "OK: $nombre"
	else
		echo "FALLA: $nombre"
		FALLAS=$((FALLAS +1))
	fi
}

revisar "compose config" docker compose config -q
revisar "terraform fmt" terraform fmt -check -recursive

exit $((FALLAS > 0))
