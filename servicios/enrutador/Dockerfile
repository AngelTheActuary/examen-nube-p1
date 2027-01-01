# Autor: Omega
# Fecha: 2026-12-31
# Propósito: Imagen del enrutador de avisos, a partir de la base común
ARG BASE=tienda-base:1.0.0
FROM ${BASE}

LABEL org.opencontainers.image.title="tienda-enrutador"
ENV SERVICIO=enrutador PORT=9000

# El volumen hereda el dueño de esta carpeta; sin esto sería de root
USER root
RUN mkdir /datos && chown 10001:10001 /datos
USER 10001

COPY app.py .
EXPOSE 9000
CMD ["python", "app.py"]
