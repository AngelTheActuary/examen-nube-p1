# SupervisorRendido

## ¿Qué significa?
Un contenedor siguió enfermo después de 3 reinicios en 10 minutos. El supervisor dejó de intentarlo y espera a una persona.

## ¿Cómo lo confirmo?
1. `grep rendido /var/lib/tienda/metricas/supervisor.prom`
2. `docker ps --filter health=unhealthy`
3. `docker inspect -f '{{json .State.Health}}' tienda-NOMBRE-1 | jq`

## ¿Qué hacer?
1. Guarda la evidencia antes de tocar nada: `docker logs tienda-NOMBRE-1 > falla.txt 2>&1`
2. Corrige la causa: configuración, dependencia caída, memoria o versión defectuosa.
3. Reinícialo a mano: `docker restart tienda-NOMBRE-1`. Cuando vuelva a `healthy`, el supervisor cierra el aviso solo.

## ¿Cuándo escalar?
De inmediato si es `web`, porque los clientes ya lo notan. En los demás, si no sana en 15 minutos.
