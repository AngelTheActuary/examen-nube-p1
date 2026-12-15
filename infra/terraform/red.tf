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
}

resource "google_compute_subnetwork" "subred" {
  name          = "subred-examen"
  ip_cidr_range = "10.10.0.0/24"
  region        = var.region
  network       = google_compute_network.red.id
}

resource "google_compute_firewall" "permitir" {
  for_each      = var.puertos
  name          = "permitir-${each.key}"
  network       = google_compute_network.red.name
  source_ranges = [var.mi_ip_cidr]
  target_tags   = ["tienda"]

  allow {
    protocol = "tcp"
    ports    = [tostring(each.value)]
  }
}
