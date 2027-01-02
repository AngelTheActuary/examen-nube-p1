# Autor: OMEGA
# Fecha: 2026-12-15
# Proposito: versiones de Terraform y del proveedor, backend gcs y proveedor google

terraform {
  required_version = ">= 1.5"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 8.0"
    }
  }

  backend "gcs" {
    bucket = "examen-p2-afvs-tfstate"
    prefix = "examen/p2"
  }
}

provider "google" {
  project = var.proyecto
  region  = var.region
  zone    = var.zona

  default_labels = {
    examen = "p2"
  }
}
