# Reporte de fallos

## EVENTOS

| Hora | Evento |
|---|---|
| 21:17 | Commit en ensayo-incidente y etiqueta v1.0.1 |
| 21:18:20 | terraform apply de v1.0.1 |
| 21:32:05 | Empiezan las visitas |
| 21:32:20 | TasaDeErroresAlta en pending |
| 21:34:33 | TasaDeErroresAlta en firing (100% de errores) |
| 21:39:14 | Regreso a v1.0.0 con terraform apply |
| 21:50:58 | web responde 200 y la alerta ya no aparece |

## Causa

En la prueba v1.0.1 (ensayo-incidente), app.py quedó programado para responder error 500 al entrar a /, pero /salud siguió dando 200. Por eso el contenedor y la revisión de salud marcaban todo bien, y la alerta de errores tardó en sonar porque dependía de que entrara gente y esperara dos minutos.

## Corrección

Volvimos a la versión buena v1.0.0 sin mezclar la rama de prueba a main, cambiando repo_ref y recreando la máquina con terraform apply -replace=google_compute_instance.vm. Al prender otra vez, la tienda volvió a responder 200 y se quitó la alerta.

## Cambio de configuración que lo habría detectado antes
Cambiar la revisión de http://web:8080/salud a http://web:8080/ en prometheus.yml para que detecte el fallo de inmediato sin esperar visitas ni tanto tiempo, y revisar en el flujo automático que / responda 200 antes de publicar.

