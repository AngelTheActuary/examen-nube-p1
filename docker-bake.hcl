# Autor: Omega
# Fecha: 2026-12-30
# Propósito: Declaración de cómo se comstruyen las cinco umágenes de la tienda

# Versión de la imagen
variable "VERSION" {
        default="desarrollo"

        # SE va a revisar que no venga vacía ni con espacios al inicio o al final
        validation {
                condition=strlen(trimspace(VERSION)) > 0
                error_message = "Error: la variable VERSION no puede estar vacía"
        }
}

# Hash corto del commit para saber qué código trae la imagen
variable "REVISION" {
        default="desconocida"

        validation {
                condition = strlen(trimspace(REVISION)) >0
                error_message = "Error: La variable REVISION no puede estar vacía."
        }
}

# Registro donde se van a guardar y pubicar las imágenes
variable "REGISTRO" {
        default="ghcr.io/angeltheactuary"

        # Aquí se checa que no esté vacía, tenga espacios y no termine en /
        validation {
                condition = can(regex("^[a-z0-9][a-z0-9./:_-]*[a-z0-9]$", REGISTRO))
                error_message = "ERror: REGISTRO no puede estar vacío tener espacio ni terminar con '/',"
        }
}

# Fecha y hora cuándo se construyó la imagen
variable "CREADO" {
        default="desconocido"

        validation {
                condition = strlen(trimspace(CREADO)) > 0
                error_message = "ERROR: La variable CREADO No puede estar vacía."
        }
}

group "default" {
        targets = ["base", "catalogo", "web", "enrutador", "inventario"]
}

# PLANNTILLA DE CONFIGURACIÓN

# configuraciuón que heradaran tofdas las imágenes

target "_comun" {
        # Arqueitectura para los que se van a compilar
        platforms=["linux/amd64", "linux/arm64"]

        # Metadatos estándard para identificar la versión, el commit y el repositorio
        labels = {
                "org.opencontainers.image.version" = VERSION
                "org.opencontainers.image.revision" = REVISION
                "org.opencontainers.image.created" = CREADO
                "org.opencontainers.image.source" = "https://github.com/AngelTheActuary/examen-nube-p1"
        }

        # Donde se intenta leer caché en Guthub ACtions para n reconstruír todo partiendo desde cero
        cache-from = [
                "type=gha, scope=base",
                "type=gha, scope=catalogo",
                "type=gha, scope=web",
                "type=gha, scope=enrutador",
                "type=gha, scope=inventario",
        ]
}

# Plantilla para lois servicios hijos que parten de nuestgra imagen "base"
target "_hijo" {
        inherits = ["_comun"]

        # Esto hará que usen la umagen base de este mismo archivo y no se busque en internet
        contexts = {
                base = "target:base"
        }

        args = {
                BASE="base"
        }
}

# IMAGENES DE LA TIENDA

# Imagen base
target "base" {
        inherits = ["_comun"]
        context = "servicios/base"
        tags = ["${REGISTRO}/tienda-base:${VERSION}"]
        cache-to = ["type=gha, mode=max, scope=base"]

        #Argumentos que mandan al Dockerfile de la base al momento de construir
        args={
                VERSION = VERSION
                REVISION = REVISION
                CREADO = CREADO
        }
}

# Servicio de catálogo (hereda la base)
target "catalogo" {
        inherits = ["_hijo"]
        context = "servicios/catalogo"
        tags = ["${REGISTRO}/tienda-catalogo:${VERSION}"]
        cache-to = ["type=gha, mode=max, scope=catalogo"]
}

# Servucuo web (hereda la base)
target "web" {
        inherits = ["_hijo"]
        context="servicios/web"
        tags = ["${REGISTRO}/tienda-web:${VERSION}"]
        cache-to=["type=gha,mode=max,scope=web"]
}

# Servicio enrutador
target "enrutador" {
        inherits = ["_hijo"]
        context = "servicios/enrutador"
        tags = ["${REGISTRO}/tienda-enrutador:${VERSION}"]
        cache-to = ["type=gha,mode=max,scope=enrutador"]
}

# Servicio de inventario (este [arte de pytho-slim usando doe etsapas)
target "inventario" {
        inherits = ["_comun"]
        context = "servicios/inventario"
        tags = ["${REGISTRO}/tienda-inventario:${VERSION}"]
        cache-to = ["type=gha, mode=max, scope=inventario"]

        # labels para identificar el título de esta imagen
        labels = {
                "org.opencontainers.image.title" = "tienda-inventario"
        }
}

