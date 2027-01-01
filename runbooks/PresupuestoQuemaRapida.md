# PresupuestoQuemaRapida

## ¿Qué significa?
web gasta su presupuesto de errores al menos 14.4 veces más rápido de lo permitido: más de 14.4 % de errores en la última hora y también en los últimos 5 minutos. A ese ritmo, el presupuesto de 30 días se agota en unas 50 horas.

## ¿Cómo lo confirmo?
1. Abre el tablero de presupuesto y mira cuánto queda.
2. En Prometheus: `servicio:tienda_errores:proporcion5m`
3. `docker compose logs --since 10m web catalogo`

## ¿Qué hacer?
1. Primero detén el daño: si hubo una versión nueva, vuelve a la anterior.
2. Si no la hubo, revisa catalogo y sigue TasaDeErroresAlta.
3. Busca la causa de fondo cuando los clientes ya estén atendidos.

## ¿Cuándo escalar?
De inmediato si no mejora en 5 minutos. El enrutador lo reenvía solo al canal escalado.
