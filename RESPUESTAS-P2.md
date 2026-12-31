## BLOQUE 1

## P1. ¿Qué diferencia hay entre una dependencia directa y una transitiva? ¿Cual de las trece líneas originales no era directa y cómo lo comprobaste?

La dependencia directa es la que yo necesito y pondré en requirements.in aquí el código escrito la importa. Las dependencias transitivas llegan solas porque son las que piden los paquetes, la comprobación la hicé corriendo `pip-compile` donde las que no eran directas estaban: `Werkzeug, JInja2, itsdangerous, MarkupSafe, click, idna, urllib3, certifi y chardet`

## P2. ¿Qué protege fijar versiones con hashes que no protege fijar solo el n umero de versión?

Cuando uno fija un número de versión lo que pasa es que a pip solo le dice qué etiqueta va a descargar, pero si se reemplaza en un archivo de Flask en el servidor manteniendo el mismo nombre, pip lo va a instalar sin darse cuenta sin embargo los `HASHES` si detectan y pueden interrumpir la instalación si no encuentran una coincidencia, pero el `hash` no puede proteger contra vulnerabildades de alguna versión vieja.

## P3. ¿Cuándo es razonable no actualizar un paquete con un aviso abierto y qué debe quedar escrito?

Cuando el aviso aún no tiene un parche o si la función vulnerable no se usa dentro de mi código, lo que debe quedar escrito o reportado es qué paquete y avisos son, porque no nos afecta y una fecha de revisión

## PREGUNTAS DE LA SECCIÓN 2

## 2-P1 ¿Por qué probar antes de corregir?

Porque si no pruebo antes, no va a haber forma de saber si el fallo existía ni si se arregló lo solucionó

## 2-P2 ¿Por qué cambiar la llave?
Porque la llave estaba visible en el historial y no se puede borrar del historial, por eso no solo hay que ayitarla del archivo sino que hay que cambiarla para que yta no sirva esa llave

## 2-P3 ¿Qué ganan dos etapas?
Pues se ve el cambio en el tamaño y en la limpieza de la imagen final, por jemplo en imagen.txt pasó de estar en 1.72GB a estar en 205MB, cuando se jecutan en dos etapas lo que hace es que deja herramientas pesadas y dependencias de contrucción en la primera etapa y eso hace que en la imagen final se quede con solo lo necssario

## 2-P4 ¿Validar o parametrizar?
Primero se deve parametruizar y luego se debe complementar con validar, es fácil de de bloquear con la valudaci ó n ya que depende de cadenas de texto, pero cuando se parametriza el molto de la base de datos va a tratarlo como un dato evutandi una inyección SQL

## PRGEUNTAS DE LA SECCIÓN 3.

## 3-P1¿Por qué exec "$@" al final del arranque y qué pasaría con SIGTERM sin él?

Porque exec @ reemplaza el script de arranque `entrypoint.sh` por el que es el comando del servicio y heredando el PID1 en el contenedor, cuandpo hice la prueba con `alpine`, con `exec` el proceso qeudó como PID1 y sin `exec` el shell quedó como PID1 y el proceso real quedó en `PID7` (un hijo)

Sin `exec` cuando Dpcker envíe un SIGTERM para detener el contenedor la señal le va a llegar al shell pero no a la aplicacióñ y esp va a provpocar que no sepa dónde cerrar conexiones ni va a hacer un apagado ordenado.

## 3-P2 ¿Qué diferencia hay entre fijar una imagen por etiqueta y por digest? ¿Cuál puede cambiar sin que cambie tu archivo?

UNa etiqueta es un nombre que apunta a un manifiesto de imagen, alguién puede compilar y publicat una imagen bajo la misma etiqueta y esta se puede sobreescribir, pero con digest como es un hash que tiene encriptado el contenido, se ve irrepetible.

Lo que cambia sin necesidad de que cambie el archivo es la etoqueta, por eso en compose se fijaron las imagenes y si se vuelve a desplegar el archivo, el Docker va a decsragar los mismos bytes.

## 3-P3 ¿Qué diferencia práctica hay entre un secreto de Compose y una variable de entorno?

Una variable de entorno va estar disponible para todo el proceo y cualquier subproceso que se lance y esta puede quedar expuesta en las salidas de los docker inspect, los compose, los environ y en los logs o reportes de eerrores.

Un secreto de compose se monta como un archivo `tmpfs` (arhivo en memoria) dentro de cntenedor con permisos restringidos y estos no forman parte del entorno del proceso, eso va a evitar que las credenciales o las llaves se filtren dentro de `docker inspect`.
