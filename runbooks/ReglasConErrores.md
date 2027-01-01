# ReglasConErrores

## ¿Qué significa?
Prometheus no pudo calcular alguna regla en los últimos 5 minutos. Las alertas de ese grupo pueden no dispararse aunque haya un problema.

## ¿Cómo lo confirmo?
1. En http://127.0.0.1:9090/rules busca la regla marcada con error.
2. En Prometheus: `increase(prometheus_rule_evaluation_failures_total[5m])`
3. `docker compose --profile monitoreo logs --tail 50 prometheus`

## ¿Qué hacer?
1. Ejecuta la expresión de esa regla a mano para ver el error.
2. Corrígela y ejecuta `./verificar.sh`
3. `curl -X POST http://127.0.0.1:9090/-/reload`

## ¿Cuándo escalar?
Si la regla afectada es crítica, de inmediato. Si no, después de 30 minutos.
