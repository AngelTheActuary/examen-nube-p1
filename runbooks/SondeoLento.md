# SondeoLento

## ¿Qué significa?
La sonda tarda más de 1 segundo en recibir respuesta, durante al menos 2 minutos. La tienda funciona, pero lenta.

## ¿Cómo lo confirmo?
1. En Prometheus: `probe_duration_seconds`
2. `curl -s -o /dev/null -w "%{time_total}\n" http://localhost:8080/salud`
3. `docker stats --no-stream`

## ¿Qué hacer?
1. Si web o catalogo están en su límite de CPU o memoria, busca qué aumentó: tráfico o una versión nueva.
2. Si todo el equipo está cargado, sigue el procedimiento CargaAlta.

## ¿Cuándo escalar?
Si pasa de 3 segundos o dura más de 30 minutos.
