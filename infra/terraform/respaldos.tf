# Autor: OMEGA
# Fecha: 2027-01-01
# Proposito: Creación de bucket de respaldos

# BUCKET DE RESPALDOS

resource "google_storage_bucket" "respaldos" {
  name     = "${var.proyecto}-respaldos"
  location = var.region
  labels   = local.etiquetas

  # Control de acceso por IAM
  uniform_bucket_level_access = true

  # Bloquea cualquier exposición accidental del bucket
  public_access_prevention = "enforced"

  # Va a ayudar a que terraform destroy elimine el bucket aunque contenga respaldos
  force_destroy = true

  # Va aconservar versiones anteriores 
  versioning {
    enabled = true
  }
}


# PERMISOS DE LA VM SOBRE EL BUCKET DE RESPALDOS

resource "google_storage_bucket_iam_member" "respaldos_vm" {
  for_each = toset([
    "roles/storage.objectCreator",
    "roles/storage.objectViewer",
  ])

  bucket = google_storage_bucket.respaldos.name
  role   = each.value
  member = "serviceAccount:${google_service_account.vm.email}"
}
