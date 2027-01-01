# Autor: Omega
# Fecha: 2026-12-29
# Dockerfile en 2 etapas para inventario

# PRIMERA ETAPA: Instalación de paquetes
FROM python:3.15-slim@sha256:0f67aa500f18586fe4e9bb124c4431661e28e5254fddab76027fc8b8fc751b8a AS builder

WORKDIR /build
COPY requirements.txt .

# SE crea un venv para compilarlo de forma limpia a la imagen final
RUN python -m venv /venv \
	&& /venv/bin/pip install --no-cache-dir --require-hashes -r requirements.txt \
	&& /venv/bin/pip uninstall -y pip

# Segunda etapa (imagen final)
FROM python:3.15-slim@sha256:0f67aa500f18586fe4e9bb124c4431661e28e5254fddab76027fc8b8fc751b8a

# se quiyta pip y se crea el usuario 10001 y le damos permisos a /datos para la base de datos
RUN pip uninstall -y pip \
	&& useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin app \
	&& mkdir -p /datos \
	&& chown 10001:10001 /datos

WORKDIR /app

# Se ocpia lo que se necesita desde builder + el código
COPY --from=builder /venv /venv
COPY app.py config.py datos.py metricas.py rutas.py gunicorn.conf.py ./

USER 10001
EXPOSE 7000

# aquí se checa que el endpoint /salud responda para el healthcheck de docker
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:7000/salud', timeout=2)"]

CMD ["gunicorn", "--config", "gunicorn.conf.py", "app:app"]

ENV PATH="/venv/bin:$PATH" \
	PYTHONDONTWRITEBYTECODE=1

