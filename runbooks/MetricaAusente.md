# MetricaAusente

## ¿Qué significa?
La serie up de web desapareció. No es que web valga 0: Prometheus ya ni siquiera intenta leerlo, casi siempre por un cambio de configuración.

## ¿Cómo lo confirmo?
1. En Prometheus: `up{job="tienda"}`. web no aparece en la lista.
2. Revisa http://127.0.0.1:9090/targets
3. `git log --oneline -5 monitoreo/prometheus/prometheus.yml`

## ¿Qué hacer?
1. Restaura web:8080 con la etiqueta servicio: web en el trabajo tienda.
2. `docker compose --profile monitoreo up -d --force-recreate --wait prometheus`

## ¿Cuándo escalar?
Si no vuelve en 15 minutos. Mientras tanto, ninguna alerta de web es confiable.
