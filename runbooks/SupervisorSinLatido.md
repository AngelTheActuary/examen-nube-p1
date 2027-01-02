# SupervisorSinLatido

## ¿Qué significa?
El supervisor lleva más de 1 minuto sin terminar un ciclo. La tienda puede seguir bien, pero nadie reiniciará un contenedor enfermo.

## ¿Cómo lo confirmo?
1. `systemctl status tienda-supervisor.service`
2. `journalctl -u tienda-supervisor.service -n 30`
3. `cat /var/lib/tienda/metricas/supervisor.prom` y compara la hora con `date +%s`.

## ¿Qué hacer?
1. Si está detenido: `sudo systemctl start tienda-supervisor.service`
2. Si dice `start-limit-hit`, lee el error en la bitácora, corrígelo y corre `sudo systemctl reset-failed tienda-supervisor.service` antes de encenderlo.
3. Si está activo pero registra `error`, Docker no responde: revisa `systemctl status docker`.

## ¿Cuándo escalar?
Si no vuelve en 10 minutos o si Docker tampoco responde. Mientras tanto, vigila `docker ps` a mano.
