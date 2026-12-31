# Autor: Omega
# Fecha: 2026-12-20
# Propósito: Imagen base común de catalogo, web yu enrutador

# Se usa Python sonbvre Alpine para que siemrpe baje la misma imagen
FROM python:3.14.11-alpine3.25@sha256:9d944bbbe74e157fd2489f44c5217fdf29c5edde90a11f1a99626570ae0ce193

ARG VERSION=desarrollo
ARG REVISION=desconocida
ARG CREADO=desconocido

# Aquí van a estar los metadados para saber que versión trae la imagen
LABEL org.opencontainers.image.title="tienda-base" \
      org.opencontainers.image.version="$VERSION" \
      org.opencontainers.image.revision="$REVISION" \
      org.opencontainers.image.created="$CREADO" \
      org.opencontainers.image.source="https://github.com/AngelTheActuary/examen-nube-p1"

# Aquí se pasa VERSION y REVISION a ENV para que se puedan leer cuando corra el contenedor
# PYTHONUNBUFFERED va a evotar que los prints se queden atorados en el buffer y PYTHONDONTWRITEBYTECODE no va a genetrar archivos con la extensión .pyc

ENV VERSION="$VERSION" \
    REVISION="$REVISION" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Esta será la carpeta de trabajo deonde va a vivir el código de cada servicio 
WORKDIR /app

# Aquí se copian los scriots fuera de /app oara que no se borren en caso de montar un volumen en /app
COPY --chmod=755 entrypoint.sh /usr/local/bin/entrypoint.sh
COPY --chmod=644 salud.py /usr/local/lib/salud.py

# Se cambia a un usuario sin permisos de root ni de carpeta home 
RUN apk upgrade --no-cache && pip uninstall -y pip && adduser -D -H -u 10001 app
USER 10001

# Esta es una señal on la que Docker va apagar el contenedor de forma ordenada
STOPSIGNAL SIGTERM

# Cada 10s se revisa si el servicio sigue vivo corriendo el script de salud
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
        CMD ["python", "/usr/local/lib/salud.py"]

# Scriots que va a ejecutar priumero al arrancar el contenedor
ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
