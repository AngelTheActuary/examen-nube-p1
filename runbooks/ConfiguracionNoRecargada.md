# ConfiguracionNoRecargada

## ¿Qué significa?
La última recarga de Prometheus falló. Sigue trabajando con la configuración anterior, así que los cambios nuevos no están activos.

## ¿Cómo lo confirmo?
1. En Prometheus: `prometheus_config_last_reload_successful` vale 0.
2. `docker compose --profile monitoreo logs --tail 30 prometheus`
3. `docker compose --profile monitoreo exec -T prometheus promtool check config /etc/prometheus/prometheus.yml`

## ¿Qué hacer?
1. Corrige el archivo y la línea que indica promtool.
2. `curl -X POST http://127.0.0.1:9090/-/reload`
3. Si no encuentras el error, regresa al último commit que funcionaba.

## ¿Cuándo escalar?
Si no se corrige en 30 minutos. No reinicies Prometheus antes de corregir: con la configuración rota no volvería a arrancar.
