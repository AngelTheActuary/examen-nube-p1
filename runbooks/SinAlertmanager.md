# SinAlertmanager

## ¿Qué significa?
Prometheus no tiene ningún Alertmanager configurado. Las alertas se calculan, pero no se entregan a nadie. No detecta un Alertmanager apagado: de eso se encarga Vigilante.

## ¿Cómo lo confirmo?
1. En Prometheus: `prometheus_notifications_alertmanagers_discovered` debe ser 1.
2. Revisa el bloque alerting de monitoreo/prometheus/prometheus.yml

## ¿Qué hacer?
1. Restaura el destino alertmanager:9093 en ese bloque.
2. `docker compose --profile monitoreo up -d --force-recreate --wait prometheus`
3. Confirma que la métrica vuelva a 1.

## ¿Cuándo escalar?
De inmediato, y por teléfono o mensaje directo: este aviso puede no llegar por los canales normales.
