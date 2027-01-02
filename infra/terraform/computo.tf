# Autor: Omega
# Fecha: 2026-12-15
# Proposito: Crear la cuenta de servicioo con los roles IAM, el disco y la maquina vierual vm-tienda

# IDENTIDAD DE LA VM
resource "google_service_account" "vm" {
  account_id   = "sa-vm-${local.prefijo}"
  display_name = "Identidad de vm-tienda"
}

# Se cteat un recurso IAM por cada rol y uso google_project_iam_member para evitar sobreescribir algún otro permiso del proyetcop
resource "google_project_iam_member" "vm" {
  for_each = local.roles_vm
  project  = var.proyecto
  role     = each.value
  member   = "serviceAccount:${google_service_account.vm.email}"
}

# BUsacra la imagen más receiente de UBUNTU 24.04 LTS
data "google_compute_image" "ubuntu" {
  family  = "ubuntu-2404-lts-amd64"
  project = "ubuntu-os-cloud"
}

# DISCO PARA DATOS PERSISTENTES
resource "google_compute_disk" "datos" {
  name   = "tienda-datos"
  type   = "pd-standard"
  size   = 10
  zone   = var.zona
  labels = local.etiquetas
}

# MÁQUINA VIRTUAL

resource "google_compute_instance_template" "vm" {
  name_prefix  = "plantilla-${local.prefijo}-"
  machine_type = "e2-small"
  region       = var.region
  tags         = [local.prefijo]
  labels       = local.etiquetas

  # Disco de arranque que nace de la imagen propia 
  disk {
    boot         = true
    auto_delete  = true
    source_image = data.google_compute_image.tienda_base.self_link
    disk_size_gb = 20
    disk_type    = "pd-standard"
    labels       = local.etiquetas
  }

  # dico de datos device_name qu eva a definir el enlace que busca cloud-init:
  disk {
    boot        = false
    auto_delete = false
    source      = google_compute_disk.datos.name
    device_name = "tienda-datos"
  }

  # Interfaz de red que está contecatda a una sunred personalizada y access_congi va a solicitar una IP pública 
  network_interface {
    subnetwork = google_compute_subnetwork.subred_examen.id
    access_config {
      nat_ip = google_compute_address.web.address
    }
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

  # Metadatos de arranque
  metadata = {
    user-data      = file("${path.module}/../vm/cloud-init.yaml")
    enable-oslogin = "TRUE"
  }

  # Validación
  lifecycle {
    create_before_destroy = true

    precondition {
      condition     = startswith(var.zona, "${var.region}-")
      error_message = "La zona ${var.zona} NO PERTENECE la REGION ${var.region}. MEJOR USA ESTA ZONA: ${var.region}-a."
    }
  }

  depends_on = [
    google_project_iam_member.vm,
  ]

}

# IMAGEN PROPIA: se busca por familia, asi Terraform toma siempre la version mas reciente
data "google_compute_image" "tienda_base" {
  family  = "tienda-base"
  project = var.proyecto
}
