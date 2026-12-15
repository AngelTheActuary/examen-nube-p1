# Autor: OMEGA
# Fecha: 2026-12-15
# Proposito: salidas: IP, URLs y comando SSH

output "ip_publica" {
  description = "IP publica efimera de vm-tienda"
  value       = google_compute_instance.vm.network_interface[0].access_config[0].nat_ip
}

output "url_web" {
  description = "URL de la tienda"
  value       = "http://${google_compute_instance.vm.network_interface[0].access_config[0].nat_ip}:${var.puertos["web"]}"
}

output "url_prometheus" {
  description = "URL de Prometheus"
  value       = "http://${google_compute_instance.vm.network_interface[0].access_config[0].nat_ip}:${var.puertos["prometheus"]}"
}

output "comando_ssh" {
  description = "Comando para entrar por SSH a la VM"
  value       = "gcloud compute ssh vm-tienda --zone ${var.zona} --project ${var.proyecto}"
}
