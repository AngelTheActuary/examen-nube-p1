# Autor: OMEGA
# Fecha: 2026-12-15
# Proposito: cuenta de servicio, roles y maquina vm-tienda

resource "google_service_account" "vm" {
  account_id   = "sa-vm-${local.prefijo}"
  display_name = "Identidad de vm-tienda"
}

resource "google_project_iam_member" "vm" {
  for_each = local.roles_vm
  project  = var.proyecto
  role     = each.value
  member   = "serviceAccount:${google_service_account.vm.email}"
}

data "google_compute_image" "ubuntu" {
  family  = "ubuntu-2404-lts-amd64"
  project = "ubuntu-os-cloud"
}

resource "google_compute_instance" "vm" {
  name                      = "vm-${local.prefijo}"
  machine_type              = "e2-micro"
  zone                      = var.zona
  tags                      = [local.prefijo]
  labels                    = local.etiquetas
  allow_stopping_for_update = true

  boot_disk {
    initialize_params {
      image = data.google_compute_image.ubuntu.self_link
      size  = 30
      type  = "pd-standard"
    }
  }

  network_interface {
    subnetwork = google_compute_subnetwork.subred_examen.id
    access_config {}
  }

  service_account {
    email  = google_service_account.vm.email
    scopes = ["cloud-platform"]
  }

  shielded_instance_config {
    enable_secure_boot          = true
    enable_vtpm                 = true
    enable_integrity_monitoring = true
  }

  metadata_startup_script = templatefile("${path.module}/arranque.sh.tftpl", {
    repo_url = var.repo_url
    repo_ref = var.repo_ref
  })

  lifecycle {
    precondition {
      condition     = startswith(var.zona, "${var.region}-")
      error_message = "La zona ${var.zona} no pertenece a la region ${var.region}. Usa una zona como ${var.region}-a."
    }
    postcondition {
      condition     = self.network_interface[0].access_config[0].nat_ip != ""
      error_message = "vm-tienda quedo sin IP publica. Revisa que network_interface tenga un bloque access_config."
    }
  }

  depends_on = [google_project_iam_member.vm]
}
