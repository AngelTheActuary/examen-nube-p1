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


## PREGUNTAS DE LA SECCIÓN 4

## 4-P1 Con un objetivo de 99 % en 30 días, ¿cuántos minutos de falla total caben en el presupuesto? ¿Cuánto del presupuesto se consume en una hora al ritmo de 14.4?

Haciendo la cuenta, 30 días tienen 43 200 minutos (30 × 24 × 60), así que como mi objetivo es el 99 %, el 1 % de margen que tengo para fallar son 432 minutos, es decir, 7.2 horas al mes. Si gastara ese margen a ritmo normal (1x), me duraría las 720 horas del mes, pero a un ritmo de 14.4 se consume mucho más rápido: en una sola hora me gasto el 2 % del presupuesto (14.4 / 720). Si el problema siguiera así sin que nadie lo corrigiera, me acabaría todo el presupuesto del mes en apenas 50 horas.

## 4-P2 ¿Por qué cada alerta de consumo exige dos ventanas a la vez y no una sola?

Pido dos ventanas porque cada una corrige el punto débil de la otra y así evito alertas engañosas. Si solo revisara la ventana de 5 minutos, bastarían unos 44 segundos de caída total para pasar el 14.4 % y disparar la alerta, aunque eso apenas gasta el 0.17 % del presupuesto del mes y sería una falsa alarma. Por otro lado, si solo mirara la de 1 hora y hubiera una caída de 10 minutos que ya se arregló, seguiría avisando casi una hora entera sin motivo. Por eso la ventana larga me confirma que el gasto sí importa y la corta me asegura que el problema sigue pasando en este momento.

## 4-P3 ¿Por qué un percentil 95 calculado con histogram_quantile es una aproximación y de qué depende su error?

Porque el histograma no guarda la duración exacta de cada petición, sino solo cuántas cayeron en cada rango o cubeta. Cuando calculo el p95 o el p99 con `histogram_quantile`, Prometheus supone que los valores se reparten parejo dentro de la cubeta y estima el resultado en medio. En mi `histograma.txt`, por ejemplo, 49 de 50 peticiones tardaron hasta 5 ms y una quedó entre 25 y 50 ms; por eso el p99 me da 37.5 ms (25 + 25 × 0.5), aunque en realidad esa petición pudo tardar cualquier cosa entre 25 y 50 ms. El tamaño del error depende de qué tan ancha sea la cubeta donde cae el percentil, e incluso si se pasa de 2.5 s me va a responder 2.5 s aunque haya tardado 20 segundos.

## 4-P4 ¿Quién avisa si Prometheus y Alertmanager se caen juntos? Explica el papel del latido.

Si Prometheus y Alertmanager se caen juntos, el que avisa es mi enrutador, porque en lugar de esperar un error se da cuenta del silencio. Para lograrlo uso la alerta `Vigilante` con `vector(1)`, que siempre está disparando y debería llegar cada 5 minutos como señal de vida; si pasan 10 minutos sin recibirla, el enrutador registra `LatidoPerdido` en el canal de emergencia. En mi prueba lo vi al apagar solo Alertmanager: el último latido llegó a las 00:40:13 y el aviso salió a las 00:50:13, pero si también se cayera Prometheus pasaría lo mismo porque dejaría de llegar el latido. El límite es que los tres viven en la misma computadora, así que si se apaga completa nadie podría avisar y haría falta un vigilante externo.

## REPSUESTAS DE LA SECCIÓN 5

## 5-P1. ¿Qué ventaja tiene que la máquina local y la de la nube usen el mismo cloud-init.yaml? ¿Qué diferencias tuviste que absorber dentro del archivo?

En que la máquina de prueba y ka que se hace en google cloud se piuede hacer de casí la misma manera, eso ayuda a que se puedan hacer ajustes en local y después hacerlo en la nube

Diferencias que hay:

- Si se corren en la nube pues puedo hacre usoa de los srevicios que hay en Google cloud, así que son cosas que debo contemplar al arrancar.
- Debo tener cuidado en que dejo de forma abierta ya que como es en la nube pues puedo exponer información dejando abierto el puerto 8080 pero en local es más directo hacer esto
- Se nombra de forma diferentre los discos, en la Cloud se busca por el enlace.

## 5-P2. ¿Qué conviene dejar horneado en la imagen y qué conviene dejar para el arranque? Da un ejemplo de cada uno

En la imagen lo que si puedo dejar sion cosas que tardan mucho en instalarse o descargarse, durante el proceso por ejemplo Ubuntu en la e2-small /salud tardó 10 minutos más o menos y con la imagen de tienda-base se redujó a un minuto y pico.

EJEMPLOS PARA DEJAR EN LA IMAGEN:
Docker, paquetes base del sistema, imágenes de los contenedores de la tienda y monitoreo, Prometheus y Grafana.

Praa dejar en el arranque lo que es conveniente es lo que cambia seguido

Ejemplo: la configuración propia del entorno como los puertos, versiones y servicios, credenciales dentro de una imagen que no es conveniente dejarlas expuestas por mucho tiempo.

## 5-P3. ¿Qué pasa con los datos del disco de arranque cuando el grupo recrea la máquina y cómo lo resuelve tu diseño?

Si el grupo empieza a notar que /salud dejó de responder y recrear la máquina, va tirar el disco de arranque y va a levantar otro desde la imagen de tienda-base, por ende se va a perder lo que esté en ese disco, se cambió la llave.

Para no perder los datos, dejé un dico, el disco se montó en /var/lib/tienda donde viven los volúmenes de los contenedores, la máquina nueva se sube y se vuelve a conectar a los mismos datos, además pues tenía respaldos en `examen-p2-afvs-respaldos`

## 5-P4. ¿Por qué entrar por túnel de IAP es más seguro que abrir el puerto 22 a tu IP?

Si abro el puerto 22 a mi IP se deja una puerta directa desde internet hacia la máquina, la IP el internet que nosotros tenemos en la casa se cambia de forma frecuente por eso en la VM se puede quedar una IP vieja para que otra persona la pueda usar, con el túnel IAP es más seguro pporque el puerto 22 no queda abierto al público ni a la IP, con `ssh iap` deja pasar el tráfic o desde Google, en el proyecto que trabajé aquí quedó en 0, también valida mi cuenta y comprueba los permisos que tengo o si no los tengo, además de que no dejo arriesgada mi IP
