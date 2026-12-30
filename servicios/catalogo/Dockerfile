# Autor: Omega
# Fecha: 2026-12-30
# Propósito: Imagen del servicio catalogo, a partir de la base común
ARG BASE=tienda-base:1.0.0
FROM ${BASE}

LABEL org.opencontainers.image.title="tienda-catalogo"
ENV SERVICIO=catalogo PORT=5000

COPY app.py .
EXPOSE 5000
CMD ["python", "app.py"]
