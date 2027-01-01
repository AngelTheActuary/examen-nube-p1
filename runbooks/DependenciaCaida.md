# DependenciaCaida

## ¿Qué significa?
web está encendido, pero su última consulta a catalogo falló. Los clientes ven errores aunque web parezca sano.

## ¿Cómo lo confirmo?
1. En Prometheus: `tienda_dependencia_arriba`
2. `docker compose ps -a catalogo`
3. `docker compose logs --tail 50 catalogo`

## ¿Qué hacer?
1. Atiende catalogo, no web: el síntoma está en uno y la causa en el otro.
2. `docker compose up -d --wait catalogo`
3. `curl -i http://localhost:8080/` debe dar 200.

## ¿Cuándo escalar?
Si catalogo no se recupera en 15 minutos, o si también se dispara PresupuestoQuemaRapida.
