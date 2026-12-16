# Autor: OMEGA
# Fecha: 2026-12-15
# Proposito: valores calculados que se reutilizan en toda la configuracion

locals {
  prefijo = "tienda"

  etiquetas = {
    sistema    = local.prefijo
    examen     = "p1"
    gestionado = "terraform"
  }

  roles_vm = toset([
    "roles/logging.logWriter",
    "roles/monitoring.metricWriter",
  ])
}
# Revisado por CI de plan
