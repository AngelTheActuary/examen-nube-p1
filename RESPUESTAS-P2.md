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
