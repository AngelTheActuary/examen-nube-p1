# ServicioCaido

## ¿Qué significa?
Prometheus lleva más de 1 minuto sin poder leer las métricas de un servicio de la tienda. Puede estar apagado, colgado o sin red.

## ¿Cómo lo confirmo?
1. En Prometheus: `up{job="tienda"}`. El servicio en 0 es el caído.
2. `docker compose ps -a`
3. `docker compose logs --tail 50 SERVICIO`

## ¿Qué hacer?
1. Lee el error de los registros antes de reiniciar: después es más difícil encontrarlo.
2. `docker compose up -d --wait SERVICIO`
3. Si falla al arrancar, vuelve a la versión anterior.

## ¿Cuándo escalar?
Si sigue caído 5 minutos después del primer aviso, o si caen dos servicios a la vez.
