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


## P5. ¿Qué pasa con un proceso que corre como PID 1 en un contenedor y no instala un manejador de SIGTERM? ¿Cómo lo notarías al detenerlo?

hay que ignorar la señal y se notaría al apagar el contenedor porque se quedará colgado unos segundos y luego Docker lo matará a la fuerza SIGKILL en vez de cerrarse rápido

## P6. ¿Qué ventaja tiene un ancla YAML frente a repetir las mismas claves en cada servicio, y qué límite tiene al combinar listas?

Usar una ancla en YAML ahorra el copiado y pegado de las mismas líneas una y otra vez en cada servicio, el limite es que al combinar las listas no las juntará ni las sumará de forma automática

## BLOQUE B. PREGUNTAS.

## B-P1: Tiempo mínimo y máximo para que ServicioCaido dispare (scrape 10 s, evaluación 15 s, for: 1m)

Sumo el mejor y el peor caso de cada parte: esperar el scrape que detecta la caída, esperar la evaluación que pone la alerta en pending, y los 60 s de for.

* Mínimo ≈ 60 s: el servicio cae justo antes de un scrape (0 s) y la evaluación ocurre justo después (0 s). La alerta entra en pending casi al instante y pasa a firing a los 60 s.
* Máximo ≈ 85 s = 10 + 15 + 60: casi pierdo un scrape (10 s), espero casi toda una evaluación (15 s) y luego corren los 60 s de for. No se suma otra evaluación, porque 60 es múltiplo de 15: la evaluación que cumple el for cae justo a los 60 s después de pending.

## B-P2: ¿Qué controla group_wait, group_interval y repeat_interval?

* group_wait: cuánto espera Alertmanager antes de mandar el primer aviso de un grupo nuevo, para juntar alertas que lleguen casi al mismo tiempo en un solo mensaje.
* group_interval: cuánto espera para mandar otro aviso cuando una alerta nueva se suma a un grupo que ya avisó.
* repeat_interval: cada cuánto manda un recordatorio si todo sigue igual (la alerta sigue activa, sin resolverse ni silenciarse).

## B-P3: ¿Para qué sirve Vigilante?

Vigilante es un latido: siempre dispara, así que siempre debe llegar. Si Prometheus o Alertmanager mueren, las alertas reales tampoco llegarían y yo no me enteraría. Si el latido deja de llegar, sé que lo que falló es el sistema de alertas. Lo ideal es que lo vigile un servicio externo, porque un monitoreo caído no puede avisar que está caído.

## B-P4: ¿Por qué la sonda necesita relabel_configs y qué pasa con instance sin la 2ª regla?

En targets de la sonda no hay un servidor que raspar, sino la URL que quiero sondear. Sin relabel, Prometheus intentaría pedir /probe directamente a http://web:8080/salud. Las reglas hacen 3 cosas: (1) pasan la URL como parámetro ?target= a Blackbox, (2) copian la URL a la etiqueta instance y (3) cambian la dirección real de raspado a blackbox:9115. Sin la segunda regla, instance valdría blackbox:9115 en todas las sondas y no sabría cuál URL falló.

## B-P5: Inhibición vs. silencio vs. mute_time_intervals

* Inhibición: automática; una alerta más importante calla a otras relacionadas. Caso: si ServicioCaido dispara, se callan las advertencias del mismo sistema, porque son síntomas de la misma causa.
* Silencio: manual y temporal, lo creo yo en Alertmanager. Caso: voy a dar mantenimiento a web y lo silencio 15 minutos para que no me avise de fallas provocadas a propósito.
* mute_time_intervals: por horario o calendario fijo. Caso: callar las advertencias en la madrugada y los fines de semana, cuando nadie está de guardia.

## B-P6: ¿A qué receptores llega una alerta crítica de anfitrión con y sin continue?

* Sin continue: solo llega a critico, porque la ruta de severidad crítica es la primera que coincide y ahí se detiene la búsqueda.
* Con continue: true: llega a critico y además a infraestructura, porque sigue bajando por las rutas y coincide con sistema="anfitrion". Lo comprobé con amtool config routes test, que respondió critico,infraestructura.

## B-P7: ¿Por qué MetricaAusente usa absent() y no up == 0?

up == 0 solo funciona si la serie existe y vale 0: detecta un servicio caído. absent() detecta que la serie desapareció por completo, por ejemplo si alguien borra el trabajo de prometheus.yml. Es la diferencia entre un sensor que marca 0 y un sensor arrancado de la pared: en el segundo caso no hay ningún 0 que comparar, así que up == 0 nunca se cumpliría.

## BLOQUE C. PREGUNTAS.

### C-P1. ¿Cómo ejecutas un solo comando con otra configuración sin cambiar la activa? Da dos formas.

1. Con la bandera --configuratio= al final del comando, por ejemplo: gcloud compute networks list --configuration=auditor

2. Con la variable CLOUDSDK_ACTIVE_CONFIG_NAME= delante del comando.
Ejemplo: CLOUDSDK_ACTIVE_CONFIG_NAME=auditor gcloud compute networks list

### C-P2. ¿Por qué el estado de Terraform va en un bucket con versionado y no en tu computadora?

Por que ese archivo guarda los recursos que existen y cómo se conectan ya que si sucede algún suceso mano estando en mi computadora como que se borrar, corrompiera o alguien del equipo necesitara trabajar se perdería el control de lo que ya se creó.

### C-P3. ¿Qué ventaja tiene suplantar una cuenta de servicio frente a descargar su archivo de llave?

Suplantar es más seguro porque no queda ningún archivo con una clave privada en mi computadora que se pueda filtrar o subir por error al repositorio

### C-P4. ¿Por qué las reglas de ciclo de vida del bucket de estado solo deben tocar versiones no vigentes?

Las reglas solo deben tocar versiones no vigentes para no borrar el estado vigente, ya que si se boorrará el estado vigente, Terraform puede olvidar qué recursos creó y podría volver a recrear las cosas, ademáß que las versiones viejas pueden servir como respaldo


## BLOQUE D. PREGUNTAS.

### D-P1. ¿Qué diferencia práctica hay entre for_each y count si mañana quitas el puerto de en medio del mapa?

Si mañana quito un elemento que está en medio de un mapa y uso for_each, Terraform solo borra ese elemento en específico por su clave y deja los demás tal como están sin moverlos. En cambio, con count, los recursos van por índice (0, 1, 2...), así que al quitar uno de en medio se recorren los índices de los que siguen y Terraform va a borrar y volver a crear esos otros recursos aunque no hayan cambiado.

### D-P2. ¿Qué significan los códigos de salida 0, 1 y 2 de terraform plan -detailed-exitcode ?

0: El plan terminó bien y no hay cambios pendientes
1: El plan falló por un error
2: El plan terminó bien y sí hay cambios pendientes

### D-P3. ¿Qué hace el bloque import y en qué se distingue de crear el recurso?

El bloque import conecta un recurso que ya existe por fuera (ya creado en la nube) con el estado de Terraform para que Terraform lo empiece a administrar desde ahí. La diferencia con crear un recurso es que al crearlo Terraform manda a hacer uno nuevo desde cero, mientras que con import toma uno que ya existe y lo mete a su estado sin pedir crearlo de nuevo (y luego ya puedes ajustar su configuración).

### D-P4. ¿En qué se distinguen validation , precondition , postcondition y check ? ¿Cuáles detienen el apply y cuál solo avisa?

validation: Revisa el valor de una variable de entrada con una condición.

precondition: Revisa una condición antes de evaluar o aplicar un recurso o salida

postcondition: Revisa una condición después de crear o actualizar un recurso

check: Hace comprobaciones de salud o reglas sobre la infraestructura

validation, precondition y postcondition detienen el proceso si fallan.

check solo avisa con una advertencia y no detiene el apply.

### D-P5. ¿Qué habría planeado Terraform al renombrar la subred sin el bloque moved ?

Si renombro la subred en la configuración y no pongo el bloque moved, Terraform VA A PENsar que la subred con el nombre viejo ya no debe existir y que hay una nueva con el nombre nuevo, entoncesx va a destruir la subred vieja y crear una subred nueva

### D-P6. ¿Qué detecta la condición de ausencia que la alerta de CPU alta nunca detectaría?

La condición de ausencia detecta cuando no llegan datos o desaparece la métrica.
La alerta de CPU alta solo revisa si el número de uso de CPU sube de cierto límite, así que si el servicio o el recolector muere y deja de mandar métricas, la CPU nunca dispara una alerta alta y el problema pasaría desapercibido.

## BLOQUE E. PREGUNTAS.

### E-P1. ¿Qué ataque evita la condición sobre sub? ¿Qué pasaría con repo:TU_USUARIO/*?

EVITA que otro repositorio o flujo que no sea el qque yo espero pueda pedir credenciales válidas.
Si yo pusiera algo muy abierto como repo: repo:TU_USUARIO/*, cualquier repositorio mío —o incluso un fork si el filtro no lo amarra bien— podría sacar tokens y publicar o tocar cosas

### E-P2. ¿Por qué id-token: write solo en publicar?

Porque los pasos de las validaciones o los que contruyen pueden correr código que viena de una Pull Request, y podría un pull rquest malicioso pedir credenciales y meterse a la nube o a algún registro.

### E-P3. Con IMMUTABLE, ¿qué pasa al re-ejecutar publicar sobre el mismo commit?

Con IMMUTABLE, si vuelvo a correr publicar sobre el mismo commit, la etiqueta o imagen ya no se puede sobrescribir

### E-P4. ¿Por qué el plan del PR usa una cuenta de solo lectura y -lock=false? ¿Qué riesgo habría si pudiera aplicar?

El plan del PR usa una cuenta de solo lectura para que solo revise qué cambios se proponen sin poder crear, borrar ni modificar infraestructura desde UNA pULL Request.

### E-P5. ¿Qué limita la condición de atributo y qué limita el enlace workloadIdentityUser? ¿Por qué las dos?

La condición de atributo limita qué identidades externas (reporisotios o rmas de github) puedan entrar a la federación; el enlace workloadIdentityUser limita qué identidad ya federada puede suplantar esa cuenta de servicio en específico.
Usar las dos es como tene run filtro anes de entrar es como tener la reservación en un bar y el cadenero sería como la llave que al ver que tienes la reservación te va a dejar pasar, es como tener dos filtros en pocas palabras.

### E-P6. ¿Qué se parece y qué cambia entre OIDC de AWS (E3) y la federación de GCP (E7)?

Se parecen en que ambos usan OIDC para que GitHub Actions obtenga credenciales temporales sin guardar llaves secretas de larga duración en el repositorio y cambia en cómo se configura cada nube ya que en AWS usas un proveedor OIDC de IAM y un rol mientgras que en GCP usas la suplantación de de servicio un (Identity Pool)

## Nota: encabezado en los archivos JSON

JSON no admite comentarios, así que el encabezado de autor, fecha y propósito va en el campo _encabezado.
AWS y Google Cloud rechazan campos desconocidos, por lo que antes de aplicarlos se quita al vuelo, sin tocar el archivo:
aws iam create-role ... --assume-role-policy-document "$(jq -c 'del(._encabezado)' infra/aws/confianza.json)"
En avisos.json la lista original quedó en el campo avisos y se usa con jq -c '.avisos' infra/aws/avisos.json.
