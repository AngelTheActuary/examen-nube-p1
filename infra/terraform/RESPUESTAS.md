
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

