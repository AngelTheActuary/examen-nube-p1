# Autor: OMEGA
# Fecha: 2026-12-15
# Proposito: red importada, subred y reglas de firewall

import {
  to = google_compute_network.red
  id = "projects/${var.proyecto}/global/networks/red-examen"
}

resource "google_compute_network" "red" {
  name                    = "red-examen"
  auto_create_subnetworks = false
  lifecycle {
    prevent_destroy = true
  }
}

resource "google_compute_subnetwork" "subred_examen" {
  name          = "subred-examen"
  ip_cidr_range = "10.10.0.0/24"
  region        = var.region
  network       = google_compute_network.red.id
}

moved {
  from = google_compute_subnetwork.subred
  to   = google_compute_subnetwork.subred_examen
}

resource "google_compute_firewall" "permitir" {
  for_each      = var.puertos
  name          = "permitir-${each.key}"
  network       = google_compute_network.red.name
  source_ranges = [var.mi_ip_cidr]
  target_tags   = [local.prefijo]

  allow {
    protocol = "tcp"
    ports    = [tostring(each.value)]
  }
}

check "firewall_cerrado" {
  assert {
    condition     = alltrue([for r in google_compute_firewall.permitir : !contains(r.source_ranges, "0.0.0.0/0")])
    error_message = "Una regla de firewall admite 0.0.0.0/0. Restringe source_ranges a var.mi_ip_cidr."
  }
}
