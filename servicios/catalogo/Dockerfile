# Autor: OMEGA
# Fecha: 2026-12-15
# Proposito: imagen del servicio catalogo
FROM python:3.12.12-alpine
LABEL org.opencontainers.image.title="catalogo" \
      org.opencontainers.image.source="https://github.com/AngelTheActuary/examen-nube-p1"
WORKDIR /app
RUN adduser -D -H -u 10001 app
COPY app.py .
USER 10001
EXPOSE 5000
HEALTHCHECK --interval=10s --timeout=2s --start-period=5s --retries=3 \
  CMD wget -qO- http://127.0.0.1:5000/salud || exit 1
CMD ["python", "-u", "app.py"]
