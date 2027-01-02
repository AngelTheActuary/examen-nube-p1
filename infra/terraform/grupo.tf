
# Autor: Omega
# Fecha: 2026-01-01
# Propósito: Dejar la tienda en un grupo administrado de una sola VM con una IP fija y para que Gooclew Cloud Project la pueda recrear por si solo cuando /salud deje de reszponder

locals {
  # Parámetros de la revisión
  mig_ruta_salud      = "/salud"
  mig_intervalo_seg   = 10
  mig_timeout_seg     = 5
  mig_fallos_seguidos = 3
  mig_ok_seguidos     = 2
  mig_espera_inicial  = 300
}

# COMPROBACIÓN DE SALUD HTTP hacia /salud

resource "google_compute_health_check" "web" {
  name = "salud-${local.prefijo}"

  check_interval_sec  = local.mig_intervalo_seg
  timeout_sec         = local.mig_timeout_seg
  unhealthy_threshold = local.mig_fallos_seguidos
  healthy_threshold   = local.mig_ok_seguidos

  http_health_check {
    request_path = local.mig_ruta_salud
    port         = var.puertos["web"]
  }
}

# IP Pública fija
resource "google_compute_address" "web" {
  name   = "ip-${local.prefijo}"
  region = var.region
  labels = local.etiquetas
}

# GRUPO ADMINISTRADO DE UNA SOLA MÁQUINA
resource "google_compute_instance_group_manager" "tienda" {
  name               = "grupo-${local.prefijo}"
  base_instance_name = "vm-${local.prefijo}"
  zone               = var.zona
  target_size        = 1

  # self_link unique se usa para que Terraform detecte cuando cambia la plantilla
  version {
    instance_template = google_compute_instance_template.vm.self_link_unique
  }

  auto_healing_policies {
    health_check      = google_compute_health_check.web.id
    initial_delay_sec = local.mig_espera_inicial
  }

  # 0Primero va a borrar la VM y luego va a crear otra maqíiona
  update_policy {
    minimal_action        = "REPLACE"
    replacement_method    = "RECREATE"
    type                  = "PROACTIVE"
    max_unavailable_fixed = 1
    max_surge_fixed       = 0
  }

  # Sin la regla del firewall el health check no va a allegar ni va a poder terinar de reiniciar las VM que estén sanas
  depends_on = [google_compute_firewall.permitir_salud]

}
