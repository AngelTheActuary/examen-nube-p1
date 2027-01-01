# PresupuestoQuemaLenta

## ¿Qué significa?
web gasta su presupuesto de errores al menos 6 veces más rápido de lo permitido: más de 6 % de errores en las últimas 6 horas y también en los últimos 30 minutos. A ese ritmo, se agota en unos 5 días.

## ¿Cómo lo confirmo?
1. Abre el tablero de presupuesto y busca cuándo empezó.
2. En Prometheus: `servicio:tienda_errores:proporcion30m`
3. `sum by (codigo) (rate(tienda_solicitudes_total{servicio="web"}[30m]))`

## ¿Qué hacer?
1. No hace falta despertar a nadie, pero sí atenderlo el mismo día.
2. Busca un error repetido en los registros y corrígelo.
3. Pospón las versiones nuevas que no sean para arreglarlo.

## ¿Cuándo escalar?
Si no se corrige en un día hábil o si se convierte en PresupuestoQuemaRapida.
