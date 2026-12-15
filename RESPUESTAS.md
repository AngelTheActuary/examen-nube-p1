## BLOQUE A. PREGUNTAS.

## P1: ¿Qué diferencia hay entre EXPOSE y ports? ¿Cuál abre tu servicio a la computadora?

EXPOSE solo sirve para documentar y avisar qué puerto usa la app adentro del contenedor, pero no publica nada.
ports: contecta el puerto del contenedor con uno de mi compitadoira, ports es el que realmente abre el servicio para poder entrar desde cualquier equipo

## P2: ¿Qué pasaría sin condition: service_healthy?

Docker arrancaría web en cuanto el otro contenedor prenda, sin esperar a que el servicio de adentro ya esté listo para recibir peticiones.
Entonces, durante esos segundos en los que todavía está cargando, web intentaría conectarse y marcaría error porque el otro servicio aún no responde.

## P3: ¿Por qué web alcanza a catalogo si catálogo no publica puertos? 

porque los dos estáb en la misma red interna que crea Docker Compose.

## P4: ¿Qué protege read_only y qué agregarías si el servicio necesitara archivos temporales?

read_only bloquea el sistema de archivos del contenedor para que nadie ni ningún proceso pueda escribir, borrar o modificar archivos ahí adentro.
agregaría un tmpfs, que guarda todo en memoria RAM de forma temporal sin quitarle la protección de solo lectura al resto del contenedor.

