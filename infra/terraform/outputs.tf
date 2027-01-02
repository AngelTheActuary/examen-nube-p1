
# Autor: Omega
# Fecha: 2027-12-01
# Proposito: POner la IP, la URL de la tienda y los comandos de acceso por tunel IAP hacia la VM, grafana y prometheius

# DATOS PARA ACCEDER A LA APLICACIÓN WEB
output "ip_publica" {
  description = "IP publica fija de la tienda"
  value       = google_compute_address.web.address
}

output "url_web" {
  description = "URL publica de la tienda"
  value       = "http://${google_compute_address.web.address}:${var.puertos["web"]}"
}

# Comandos de conexión

output "comando_ssh" {
  description = "Comando para entrar por SSH a la VM usando el tunel de IAP"
  value       = "gcloud compute ssh $(gcloud compute instances list --project ${var.proyecto} --filter=labels.sistema=${local.prefijo} --format='value(name)') --zone ${var.zona} --project ${var.proyecto} --tunnel-through-iap"
}

output "comando_tunel" {
  description = "Abre Grafana en localhost:13000 y Prometheus en localhost:19090"
  value       = "gcloud compute ssh $(gcloud compute instances list --project ${var.proyecto} --filter=labels.sistema=${local.prefijo} --format='value(name)') --zone ${var.zona} --project ${var.proyecto} --tunnel-through-iap -- -N -L 13000:127.0.0.1:3000 -L 19090:127.0.0.1:9090"
}
