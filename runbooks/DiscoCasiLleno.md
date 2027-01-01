# DiscoCasiLleno

## ¿Qué significa?
Queda menos del 15 % libre en el disco raíz. Si se llena, las bases de datos y los registros dejan de poder escribir.

## ¿Cómo lo confirmo?
1. `df -h /`
2. `docker system df`
3. `sudo du -xh --max-depth=1 /var | sort -h | tail`

## ¿Qué hacer?
1. Borra imágenes sin etiqueta: `docker image prune`
2. Borra caché de construcción: `docker builder prune`
3. Nunca uses `docker system prune --volumes`: ahí viven los datos de inventario y del enrutador.

## ¿Cuándo escalar?
Si queda menos del 5 %, o si sigue bajando después de limpiar.
