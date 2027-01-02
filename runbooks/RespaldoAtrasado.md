# RespaldoAtrasado

## ¿Qué significa?
El último respaldo exitoso tiene más de 20 minutos. La tienda funciona, pero si se pierde el disco ahora se pierden más datos de lo aceptado.

## ¿Cómo lo confirmo?
1. `systemctl list-timers tienda-respaldo.timer`
2. `journalctl -u tienda-respaldo.service -n 30`
3. `sudo ls -lh /var/lib/tienda/respaldos` y `df -h /var/lib/tienda`

## ¿Qué hacer?
1. Si el disco está lleno, libera espacio sin borrar el respaldo más reciente.
2. Si falló por permisos o por el bucket, corrige lo que diga la bitácora.
3. Haz uno a mano: `sudo systemctl start tienda-respaldo.service`. Si sale bien, la alerta se cierra sola.

## ¿Cuándo escalar?
Si pasa una hora sin un respaldo exitoso, o antes de cualquier cambio riesgoso en la máquina.
