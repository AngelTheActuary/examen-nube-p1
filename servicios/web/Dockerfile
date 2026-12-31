# Autor: Omega
# Fecha: 2026-12-30
# Propósito: Imagen del servicio web, a partir de la base común
ARG BASE=tienda-base:1.0.0
FROM ${BASE}

LABEL org.opencontainers.image.title="tienda-web"
ENV SERVICIO=web PORT=8080

COPY app.py .
EXPOSE 8080
CMD ["python", "app.py"]
