# Vigilante

## ¿Qué significa?
Es el latido del sistema de alertas. Siempre está activa, y eso es lo normal. El problema es que deje de llegar: entonces el enrutador registra LatidoPerdido en el canal emergencia.

## ¿Cómo lo confirmo?
1. En Prometheus: `time() - enrutador_ultimo_latido_timestamp_seconds`. Más de 600 segundos es un latido perdido.
2. `docker compose --profile monitoreo ps -a prometheus alertmanager enrutador`

## ¿Qué hacer?
1. Si está llegando, no hagas nada.
2. Si dejó de llegar, sigue el camino del aviso: prometheus, alertmanager, enrutador. Enciende el primero que falte con `docker compose --profile monitoreo up -d --wait`
3. Comprueba que LatidoPerdido pase a resuelto.

## ¿Cuándo escalar?
De inmediato si no se recupera al primer intento: sin latido, ninguna otra alerta es confiable.
