<!-- Autor: Omega -->
<!-- Fecha: 2026-12-26 -->
<!-- Propósito: Registrar las vulnerabilidades del inventario y colocar las decisiones -->

# Seguridad de inventario

| Paquete y versión | Aviso | Severidad | Corregido en | ¿Nos afecta? | Decisión |
|---|---|---|---|---|---|
| requests 2.25.1 | CVE-2023-32681 | MEDIUM | 2.31.0 | `precio()` solo consulta a `catalogo` en la red interna, sin proxy con credenciales. | Actualizar |
| PyYAML 5.3.1 | CVE-2020-14343 | CRITICAL | 5.4 | Sí, crítica, en `carga()`, `datos=yaml.load(request.data, Loader=yaml.Loader)` deserializa el cuerpo crudo enviado por el cliente con un cargador inseguro. Aunque pide `X-Api-Key`, la llave está escrita en `app.py` y en el `Dockerfile` del repositorio que lo tengo público así que cualquiera puede usarla | Actualizar (y cambiar a `yaml.safe_load` en 2.2) |
| Werkzeug 2.2.2 | CVE-2023-25577 | HIGH | 2.2.3 | Sí, aunque `carga()` lee `request.data`, Flask/Werkzeug ejecuta internamente el parser de formularios si el cliente manda `Content-Type: multipart/form-data`. Solo requiere enviar la llave correcta en `X-Api-Key` (que es pública en el repositorio) | Actualizar |
| Werkzeug 2.2.2 | CVE-2024-34069 | HIGH | 3.0.3 | Sí, ya que el aviso trata sobre el depurador interactivo de Werkzeug, y la última línea de `app.py` levanta el servidaor con `app.run(host="0.0.0.0", port=7000, debug=True)` | Actualizar y remplazar por `gunicorn` sin `debug=True` en 2.2 |
| Flask 2.2.2 | CVE-2023-30861 | HIGH | 2.3.2, 2.2.5 | No, el aviso afecta cookies de sesión cacheados por un proxy, y el servicio no importa ni utiliza `session` en ninguna ruta ni tiene una `SECRET_KEY` configurada | Actualizar |
| Jinja2 3.1.2 | CVE-2024-22195 | MEDIUM | 3.1.3 | No, porque el aviso está en el filtro `xmlattr` de plantillas HTML, pero `app.py` no renderiza plantillas ni usa `render_template`, todas las respuestas son JSON o texto | Actualizar |
| gunicorn 20.1.0 | CVE-2024-1135, CVE-2024-6827 | HIGH | 22.0.0 | No, está instalado en `requirements.txt`, pero el `Dockerfile` ejecuta `CMD python app.py` (es un servidor de Flask) por eso `gunicorn` no corre | Actualizar y usar en `CMD` en 2.3 |
| urllib3 1.26.4 | CVE-2021-33503, CVE-2023-43804, CVE-2025-66418, CVE-2025-66471, CVE-2026-21441, CVE-2026-44431, CVE-2026-97687, CVE-2026-97689 | HIGH | 2.8.0 | Sí, pero a nivel bajo porque solo se conecta a `CATALOGO_URL` (`http://cataogo:5000`) dentro de la red interna | Actualizar |
| certifi 2020.12.5 | CVE-2023-37920 (HIGH), CVE-2026-144304 (CRITICAL) | HIGH / CRITICAL | 2026.10.18 | No, por ahora. `certifi` valida certificados HTTPS, pero `precio()` habla con `catalogo` por HTTP `http://catalogo:5000` y también tiene `verify=False`, así que no usa los certificados | Actualizar |
| jaraco.context 5.3.0 / wheel 0.45.1 | CVE-2026-23949 (jaraco.context), CVE-2026-24049 (wheel) | HIGH | 6.1.0 / 0.46.2 | No porque el código de `app.py` no los importa ni aparecen en `requirements.txt` y vienen preinstalados dentro de la imagen base `python:3.9` | Retirar cambiando la imagen base |
| Imagen base python: 3.9 (Debian) | 3,384 avisos altos o críticos del total de 18,503 | HIGH / CRITICAL | Python con soporrte vigente | Sí porque python 3.9 no está recibiendo soporte | Sustituír en la tarea 1.4 |

# 1.3 Notas de saltos de versión mayor

- ** MarkupSafe (`2.1.1 -> 3.0.4`): ** Lo que hace es retirar el soporte en Python 3.7 y 3.8., así como los métodos de `Markup`, no tuve que cambiar nada en el código de `app.py` porque mi servicio no lo importa ni renderiza plantillas y solo llega como dependencia interna de Jinja2 y Flask.
- ** PyYAML (`5.3.1 -> 6.0.5`): ** En PyYAML 6 ahora es obligatorio pasar el argumento `Loader` al llamar a `yaml.load()`, el código ya funcionaba sin cambios porque en `carga()` la línea ya tiene `yam.load(request.data, Loader=yaml.Loader)` aunque eso no quita que sea inseguro.
- ** gunicorn (`20.1.0 -> 27.0.1`): ** cambia la seguridad en el manejo de peticiones de tipo HTTP dejando atrás el soporte para versiones viejas de Python, no se ajustó nada en el código porque el `Dockerfile` heredado aún arranca con el `CMD Python app.py` y no ejecuta gunicorn.
- ** certifi (`2020.12.5 -> 2026.11.20`): ** Esto actualiza los paquetes de certificados, la razon por la que no se modificó el código es porque `precio()` invoca a `catalogo` pot HTTP plano y con `verify=false`.
- ** urllib3: (`1.26.4 -> 2.8.1`): ** Ya no hay soporte para la versión 2 y se endurecieron alfunas validaciones internas, no se cambia nada en el código porque el código no la importa directamente, solo usa `requests` poor debajo para hacer un `GET` sencillo.
- ** idna (`2.10 -> 3.22`): ** Se salta a algo más de 3.0 para dejar el soporte de Python2, no se cambia nada porque `requests` hace consumo de forma interna y en la red interna solo consulto al nombre `catalogo`.
- ** Werkzeug (`2.2.2 -> 3.1.9`): y Flask (`2.2.2 -> 3.1.3`): ** No arranca porque `Flask 2.2.2` hace `from werkzeug.urls import url_quote` y además `Werkzeug 3` ya no tienen esa función, al actualizar Flask a `3.1.3` el servicio se volvió a levantar.
