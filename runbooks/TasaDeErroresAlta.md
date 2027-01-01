# TasaDeErroresAlta

## ¿Qué significa?
Más del 3 % de las respuestas de un servicio fueron errores 5xx durante al menos 2 minutos. La falla es del servidor, no del cliente.

## ¿Cómo lo confirmo?
1. En el tablero de servicios, mira qué servicio y desde qué hora.
2. En Prometheus: `sum by (servicio, codigo) (rate(tienda_solicitudes_total[2m]))`
3. `docker compose logs --since 10m SERVICIO`

## ¿Qué hacer?
1. Si es 502 en web, revisa catalogo.
2. Si empezó justo después de publicar una versión, vuelve a la anterior.
3. Si no, corrige lo que indique el registro.

## ¿Cuándo escalar?
Si dura más de 15 minutos o si se dispara una alerta de presupuesto.
