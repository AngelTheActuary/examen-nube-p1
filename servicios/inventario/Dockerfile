FROM python:3.14-slim@sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0
ADD . /app
WORKDIR /app
RUN apt-get update && apt-get install -y iputils-ping
RUN pip install --require-hashes -r requirements.txt && pip uninstall -y pip
# ENV API_KEY=inv-$$$$$$$$$$$$
# EN P4 se pidió borrar API_KEY
EXPOSE 7000
CMD ["gunicorn", "--config", "gunicorn.conf.py", "app:app"]
