# SondaWebFalla

## ¿Qué significa?
La sonda pide /salud a web, como lo haría un cliente, y no recibe un 200. La tienda puede estar inaccesible aunque el contenedor siga encendido.

## ¿Cómo lo confirmo?
1. En Prometheus: `probe_success{job="sonda"}`
2. `curl -i http://localhost:8080/salud`
3. Si curl responde 200, la falla puede estar en blackbox: `docker compose --profile monitoreo logs --tail 50 blackbox`

## ¿Qué hacer?
1. Si web no responde: `docker compose logs --tail 50 web` y después `docker compose restart web`
2. Si solo falla la sonda: `docker compose --profile monitoreo restart blackbox`

## ¿Cuándo escalar?
De inmediato si los clientes no pueden entrar. Si solo falla la sonda, después de 15 minutos.
