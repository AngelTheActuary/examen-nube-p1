# Autor: Omega
# Fecha: 2026-12-30
# Propósito: aquí se abervian los comandos para cada tarea del proyect del examen

# Aquí se configura la shell para que cualquier error detenhga la ejecución
SHELL := bash
.SHELLFLAGS := -euo pipefail -c

# se va a correr ayuda por defecto cuando alguién escriba make así sin nada
.DEFAULT_GOAL := ayuda

# esta etiqueta es de versión actual va a marcar -dirty y quitar la v en caso de que halla cambios sin guardar
VERSION :=$(shell git describe --tags --match 'v*' --always --dirty | sed 's/^v//')
REVISION := $(shell git rev-parse --short HEAD)
CREADO := $(shell git log -1 --format=%cI)

# exporta las variabkles [para qe docker buildx bake las piueda leer
export VERSION REVISION CREADO

###################### ATAJOS #############

# comando base buildx bake apuntando a nuestro archuivo
BAKE := docker buildx bake -f docker-bake.hcl

# este es un comando base de docker compose incluye el perfil de monitoreo
COMPOSE := docker compose --profile monitoreo

# ruta al python del entorno virtual
PYTHON ?= $(HOME)/pruebas-inv/bin/python

# Imagen fija de Trivy
TRIVY := aquasec/trivy:0.77.0@sha256:6c905f47039ccead7e05e9c452b9a880e02d5a410d7eb6b70fa71fd9f7f54a36 

# Lista de imagenes
IMAGENES := base catalogo web enrutador inventario

.PHONY: ayuda construir probar auditar verificar arriba abajo publicar limpiar

########### TAREAS DEL PROYECTO ###########

# Va a buscar las lineas que tengasn "##" en este archivo y va a rimprimirlo en el menú de ayuda
ayuda: ## Va a mostrar esta lista
	@echo "Versión: $(VERSION)"
	@grep -E '^[a-z]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  %-10s %s\n", $$1, $$2}'

# contrucción de imagenes para linux/amd64 y las va a cargar en el Docker
construir: ## Construye las imágenes para esta máquina
	$(BAKE) --set '*.platform=linux/amd64' --load $(IMAGENES)

# Va a entrar la carpeta de inventario y va a correr los tests con pytest
probar: ## Ejecutará las pruebas de inventario
	cd servicios/inventario && $(PYTHON) -m pytest -q pruebas

# Primero va a construír las imágenes y va a pasar a Trivy, falla si encuentra vulnerabilidades del tipo HIGH o CRITICAL que ya estén parchadas
auditar: construir ## Busca vulnerabilidades altas y críticas con parche
	for imagen in $(IMAGENES); do \
		echo "Auditando tienda-$$imagen:$(VERSION)..."; \
		docker run --rm \
			-v /var/run/docker.sock:/var/run/docker.sock \
			--security-opt label=disable \
			-v trivy-cache:/root/.cache \
			$(TRIVY) image \
			--scanners vuln \
			--severity HIGH,CRITICAL \
			--ignore-unfixed \
			--exit-code 1 \
			"ghcr.io/angeltheactuary/tienda-$$imagen:$(VERSION)"; \
	done

# Va a a correr el script que checa Compose, Prometheus, Alertmanager y Terraform
verificar: ## Este revisa Compose, Prometheus, Alertmanager y Terraform
	./verificar.sh

# Va a leventar los contenedores en segundo plano reconsttuyendo siu hay cambios
arriba: ## Levanta la tienda y el monitoreo
	$(COMPOSE) up -d --build

# Apaga y quita los contenedores
abajo: ## Apaga pero conservando los datos
	$(COMPOSE) down

# Sube las imágenes al registro ghcr.io no va a dejar públicat si hay cambios sin commit
publicar: ## Publica las imágenes en ghcr.io
	@case "$(VERSION)" in \
		*-dirty) \
			echo "Error, hay cambios sin commit, no se puede publicar" >&2; \
			exit 1 ;; \
	esac
	$(BAKE) --push $(IMAGENES)

# Aquí va a borrar las imágenes locales de esta version y limpia de python y pytest
limpiar: ## Borrará las imágenes de esta versión y cachés, conservando los datos
	for imagen in $(IMAGENES); do \
		docker image rm -f "ghcr.io/angeltheactuary/tienda-$$imagen:$(VERSION)" || true; \
	done
	find servicios -type d \( -name __pycache__ -o -name .pytest_cache \) -prune -exec rm -rf {} +
