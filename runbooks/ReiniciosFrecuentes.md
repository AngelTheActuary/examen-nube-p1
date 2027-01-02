# ReiniciosFrecuentes

## ¿Qué significa?
El supervisor reinició el mismo contenedor más de 2 veces en 10 minutos. Reiniciar alivia el síntoma, pero no quita la causa.

## ¿Cómo lo confirmo?
1. `journalctl -u tienda-supervisor.service | grep reiniciar | tail`
2. `docker logs --tail 50 tienda-NOMBRE-1`
3. `docker stats --no-stream`, para ver si le falta memoria o procesador.

## ¿Qué hacer?
1. Busca en los registros el primer error, no el último.
2. Si empezó después de un despliegue, regresa a la versión anterior.
3. Si llega a su límite de memoria, súbelo o reduce la carga.

## ¿Cuándo escalar?
Si aparece SupervisorRendido para el mismo contenedor: ya no habrá más reinicios automáticos.
