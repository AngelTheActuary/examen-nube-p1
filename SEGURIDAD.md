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

- **MarkupSafe (`2.1.1 -> 3.0.4`):** Lo que hace es retirar el soporte en Python 3.7 y 3.8. Además, métodos de `Markup` como `strip` ya no escapan su argumento. No tuve que cambiar nada en el código de `app.py` porque mi servicio no lo importa ni renderiza plantillas y solo llega como dependencia interna de Jinja2 y Flask.
- **PyYAML (`5.3.1 -> 6.0.5`):** En PyYAML 6 ahora es obligatorio pasar el argumento `Loader` al llamar a `yaml.load()`, el código ya funcionaba sin cambios porque en `carga()` la línea ya tiene `yaml.load(request.data, Loader=yaml.Loader)` aunque eso no quita que sea inseguro.
- **gunicorn (`20.1.0 -> 27.0.1`):** cambia la seguridad en el manejo de peticiones de tipo HTTP dejando atrás el soporte para versiones viejas de Python, no se ajustó nada en el código porque el `Dockerfile` heredado aún arranca con el `CMD Python app.py` y no ejecuta gunicorn.
- **certifi (`2020.12.5 -> 2026.11.20`):** Esto actualiza los paquetes de certificados, la razon por la que no se modificó el código es porque `precio()` invoca a `catalogo` pot HTTP plano y con `verify=false`.
- **urllib3: (`1.26.4 -> 2.8.1`):** La versión 2 dejó de soportar versiones viejas de Python y OpenSSL, y endureció algunas validaciones internas, no se cambia nada en el código porque el código no la importa directamente, solo la usa `requests` por debajo para hacer un `GET` sencillo.
- **idna (`2.10 -> 3.22`):** Se salta a algo más de 3.0 para dejar el soporte de Python2, no se cambia nada porque `requests` hace consumo de forma interna y en la red interna solo consulto al nombre `catalogo`.
- **Werkzeug (`2.2.2 -> 3.1.9`): y Flask (`2.2.2 -> 3.1.3`):** No arranca porque `Flask 2.2.2` hace `from werkzeug.urls import url_quote` y además `Werkzeug 3` ya no tienen esa función, al actualizar Flask a `3.1.3` el servicio se volvió a levantar.

# 1.4 Riesgos aceptados

Nota: el contenedor heredado todavía corre como `root`, por lo que si alguien logra explotar una vulnerabilidad, el impacto va a ser más grande. Se corrige en la tarea 2.3 con el usuario 10001.

| Origen | Avisos | ¿Por qué se acepta? | Fecha de revisión |
| --- | --- | --- | --- |
| sqlite | CVE-2026-119373, CVE-2026-119374, CVE-2026-119379, CVE-2026-119586, CVE-2026-154739, CVE-2026-154740 | Lo categorizare en un nivel bajo de exposición. Son 6 avisos: cuatro piden FTS5, uno changesets de sesión y el otro el comando `.recover` del programa `sqlite3`, en el código de `app.py` solo se usa una tabla normal llamada `existencias` desde Python y `execute()` no va a dejar encadenar varias instrucciones. La inyección SQL se corrige en el bloque 2 y aún no hay parche en Debian 13 | 2027-01-27 |
| util-linux | CVE-2026-76642, CVE-2026-78408, CVE-2026-78409, CVE-2026-78410 | Pide montar discos o usar `nsenter` con privilegios. Como mi servicio es solo una API en Flask, no se ejecuta `mount` ni `nsenter` además no hay parche de Debian 13 | 2027-01-27 |
| glibc | CVE-2026-146838 | Lo coloco en un nivel bajo porque el fallo está en la conversión de las codificaciones de texto y la imagen depende de `glibc`. Pero `app.py` no hace conversiones arbitrarias espuestas al usuario y aún no hay parche en Debian13 | 2027-01-27 |
| ncurses | CVE-2025-69720 | Afecta los programas de la terminal interactivos, dentro del contenedor no abrimos terminales en producción ni el servicio usa nada en consola, aún no hay parche en Debian 13 | 2027-01-27 |
| systemd | CVE-2026-16742 | `systemd-homed` para escalar privilegios locales `systemd` no corre dentro de este contenedor porque el proceso principal es en Python y aún no hay parche en Debian13 | 2027-01-27 |
| acl | CVE-2026-54369 | Requiere que un usuario local siga enlaces usando `libacl`, el contenedor solo corre el servicio web y no tiene varios usuarios locales y aún no hay parche en Debian 13 | 2027-01-27 |
| dpkg | CVE-2026-91094 | Aquí requerimos extraer un paquete fuente quilt malicioso; después de construir la imagen, el servicio nunca ejecuta `dpkg` y no hay parche en Debian 13 | 2027-01-27 |
| perl-Archive-Tar | CVE-2026-9538 | Se necesita abrir un archivo .tar malicioso, `app.py` no recibe ni lee archivos `.tar` en ninguna ruta y aún no hay parche en Debian 13 | 2027-01-27 |
 
## 2.2 LLaves comprometidas

En la revisión encontré una API key escrita en el código del servicio `inventario` con terminación en `-PRODUCCION`

* **Dónde estuvo:** La llave estuvo en `servicios/inventario/app.py` y en `servicios/inventario/Dockerfile`
* **Desde cuando: ** Desde el día 26 de Dic a las 23:32 cuándo se subió `app.py` al repositorio
* **Acción tomada: ** Como estuvo el historial de este repositorio es público y se comprometió la llave, pues la eliminé del código y del `Dockerfile` y el servicio lee la llave desde un archivo externo y la variable donde lo lee se llama `API_KEY_FILE`, esta llave vieja que fue expuesta no se puede reutilizar y cuando se queira egenerar una nueva para montar un desplique se debe generar de forma secreta fuera del repositorio y no exponerla
