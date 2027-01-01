# MemoriaBaja

## ¿Qué significa?
Queda menos del 10 % de memoria disponible. Si se agota, el sistema termina procesos por su cuenta.

## ¿Cómo lo confirmo?
1. `free -h`, columna available.
2. `docker stats --no-stream`
3. `ps aux --sort=-%mem | head`

## ¿Qué hacer?
1. Cierra lo que no sea de la tienda.
2. Si un contenedor crece sin parar, guarda sus registros y reinícialo.
3. Si el consumo es legítimo, el equipo necesita más memoria.

## ¿Cuándo escalar?
Si el sistema ya terminó un proceso (`journalctl -k | grep -i oom`) o si vuelve a ocurrir en el mismo día.
