# Autor: OMEGA
# Fecha: 2026-12-15
# Proposito: canal de correo y politicas de CPU alta y de ausencia de datos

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
  enabled               = var.alertas_activas
  severity              = "WARNING"
  user_labels           = { sistema = local.prefijo, examen = "p2" }
  notification_channels = [google_monitoring_notification_channel.correo.id]

  conditions {
    display_name = "CPU mayor a 80 % durante 2 minutos"
    condition_threshold {
      filter          = "resource.type = \"gce_instance\" AND metric.type = \"compute.googleapis.com/instance/cpu/utilization\" AND metadata.user_labels.sistema = \"${local.prefijo}\""
      comparison      = "COMPARISON_GT"
      threshold_value = 0.8
      duration        = "120s"
      aggregations {
        alignment_period     = "60s"
        per_series_aligner   = "ALIGN_MEAN"
        cross_series_reducer = "REDUCE_MAX"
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
      1. Entra por el tunel de IAP y revisa `docker stats` para ver qué contenedor consume.
      2. Revisa `sudo tail -50 /var/log/cloud-init-output.log` por si un arranque quedó en bucle.
      3. Revisa en Prometheus (por el tunel SSH) si el tráfico subió.
      4. Si no se explica en 30 min, deten el grupo con `gcloud compute instance-groups managed resize grupo-tienda --size 0 --zone us-central1-a`.
    MD
  }
}

resource "google_monitoring_alert_policy" "sin_datos" {
  display_name          = "vm-tienda sin datos"
  combiner              = "OR"
  enabled               = var.alertas_activas
  severity              = "CRITICAL"
  user_labels           = { sistema = local.prefijo, examen = "p2" }
  notification_channels = [google_monitoring_notification_channel.correo.id]

  conditions {
    display_name = "vm-tienda dejo de reportar CPU"
    condition_absent {
      filter   = "resource.type = \"gce_instance\" AND metric.type = \"compute.googleapis.com/instance/cpu/utilization\" AND metadata.user_labels.sistema = \"${local.prefijo}\""
      duration = "300s"
      aggregations {
        alignment_period     = "60s"
        per_series_aligner   = "ALIGN_MEAN"
        cross_series_reducer = "REDUCE_MAX"
      }
    }
  }

  documentation {
    mime_type = "text/markdown"
    content   = <<-MD
      ## vm-tienda dejo de reportar metricas
      1. Revisa si la VM esta encendida: `gcloud compute instances list`.
      2. Si esta encendida, entra por el tunel de IAP y revisa la carga y el agente.
      3. Si se apago sola, revisa la consola serie y espera a que el grupo la recree.
    MD
  }
}
