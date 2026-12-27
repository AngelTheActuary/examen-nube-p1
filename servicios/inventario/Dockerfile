FROM python:3.11
ADD . /app
WORKDIR /app
RUN apt-get update && apt-get install -y iputils-ping curl vim
RUN pip install --require-hashes -r requirements.txt
ENV API_KEY=inv-9f2c7a1e-PRODUCCION
EXPOSE 7000
CMD python app.py
