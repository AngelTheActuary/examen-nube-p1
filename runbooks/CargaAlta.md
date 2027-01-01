# CargaAlta

## ¿Qué significa?
Hay más de 1.5 procesos esperando por cada CPU durante 5 minutos. Todo responde más lento.

## ¿Cómo lo confirmo?
1. `uptime`, y compáralo con el número de CPU que da `nproc`
2. `docker stats --no-stream`
3. `top`

## ¿Qué hacer?
1. Identifica el proceso. Si es una construcción o un respaldo, espera a que termine.
2. Si es un servicio de la tienda, revisa su tráfico y sus registros.

## ¿Cuándo escalar?
Si dura más de 30 minutos o si también se dispara SondeoLento.
