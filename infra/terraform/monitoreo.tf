# Autor: OMEGA
# Fecha: 2026-12-15
# Proposito: canal de correo y politica de CPU alta

resource "google_monitoring_notification_channel" "correo" {
  display_name = "Correo del vigilante"
  type         = "email"
  labels = {
    email_address = var.correo_alertas
  }
}

resource "google_monitoring_alert_policy" "cpu_alta" {
  display_name          = "CPU alta en vm-tienda"
  combiner              = "OR"
  notification_channels = [google_monitoring_notification_channel.correo.id]

  conditions {
    display_name = "CPU mayor a 80 % durante 2 minutos"
    condition_threshold {
      filter          = "resource.type = \"gce_instance\" AND metric.type = \"compute.googleapis.com/instance/cpu/utilization\" AND metric.labels.instance_name = \"vm-tienda\""
      comparison      = "COMPARISON_GT"
      threshold_value = 0.8
      duration        = "120s"
      aggregations {
        alignment_period   = "60s"
        per_series_aligner = "ALIGN_MEAN"
      }
    }
  }

  alert_strategy {
    auto_close = "1800s"
  }

  documentation {
    mime_type = "text/markdown"
    content   = <<-MD
      ## CPU alta en vm-tienda
      1. Entra por SSH y revisa `docker stats` para ver qué contenedor consume.
      2. Revisa `sudo tail -50 /var/log/arranque.log` por si un arranque quedó en bucle.
      3. Revisa en Prometheus (puerto 9090) si el tráfico subió.
      4. Si no se explica en 30 min, apaga la VM con `gcloud compute instances stop vm-tienda`.
    MD
  }
}
