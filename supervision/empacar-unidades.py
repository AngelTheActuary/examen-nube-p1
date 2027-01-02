#!/usr/bin/env python3

# Autor: Omega
# Fecha: 2027-01-01
# Propósito: Copiar las unidades de supervision/unidades/ dentro de cloud-init.yaml

import sys
from pathlib import Path

CARPETA_RAIZ = Path(__file__).resolve().parent.parent
CARPETA_UNIDADES = CARPETA_RAIZ / "supervision" / "unidades"
ARCHIVO_CLOUD_INIT = CARPETA_RAIZ / "infra" / "vm" / "cloud-init.yaml"

MARCA_INICIO="# INICIO DE UNIDADES estan escritas en la ruta: supervision/empacar-unidades.py \n"
MARCA_FIN="#FIN DE UNIDADES\n"

def listar_unidades(carpeta):
    # Regresa lpos archivos .service y .timer
    if not carpeta.is_dir():
        sys.exit(f"Error: no existe la carpeta {carpeta}")

    archivos = []
    for elemento in carpeta.iterdir():
        if elemento.is_file() and elemento.suffix in (".service", ".timer"):
            archivos.append(elemento)

    archivos.sort(key=lambda ruta: ruta.name)
    return archivos

def convertir_unidad_a_yaml(ruta_unidad):
    lineas_salida = [
        f"  - path: /etc/systemd/system/{ruta_unidad.name}\n",
        "    owner: root:root\n",
        '    permissions: "0644"\n',
        "    content: |\n",
    ]

    contenido = ruta_unidad.read_text(encoding="utf-8")
    for linea in contenido.splitlines():
        if linea.strip() == "":
            lineas_salida.append("\n")
        else:
            lineas_salida.append(f"      {linea.rstrip()}\n")

    lineas_salida.append("\n")
    return lineas_salida

def armar_bloque_unidades(archivos):
    lineas_bloque = [MARCA_INICIO]
    for archivo in archivos:
        lineas_bloque.extend(convertir_unidad_a_yaml(archivo))
    lineas_bloque.append(MARCA_FIN)
    return "".join(lineas_bloque)


def actualizar_texto_cloud_init(texto_actual, bloque_nuevo):
    pos_inicio = texto_actual.find(MARCA_INICIO)
    if pos_inicio != -1:
        pos_fin = texto_actual.find(MARCA_FIN, pos_inicio + len(MARCA_INICIO))
        if pos_fin == -1:
            sys.exit("Está la marca de INICIO PERO NO ESTÁ la marca de fin en cloud-init.yaml")
        parte_antes = texto_actual[:pos_inicio]
        parte_despues = texto_actual[pos_fin + len(MARCA_FIN) :]
        return parte_antes + bloque_nuevo + parte_despues

    #COLOCA EL BLOque al final de write_files
    pos_runcmd = texto_actual.find("runcmd:\n")
    if pos_runcmd == -1:
        sys.exit("ERROR/ No está la sección runcdm en cloud-init.yaml")
    parte_antes = texto_actual[:pos_runcmd]
    parte_despues = "\n" + texto_actual[pos_runcmd:]
    return parte_antes + bloque_nuevo + parte_despues

def main():
    solo_revisar = "--revisar" in sys.argv[1:]

    if not ARCHIVO_CLOUD_INIT.is_file():
        sys.exit(f"ERROR, no está {ARCHIVO_CLOUD_INIT}")
    unidades = listar_unidades(CARPETA_UNIDADES)
    bloque_unidades = armar_bloque_unidades(unidades)

    contenido_actual = ARCHIVO_CLOUD_INIT.read_text(encoding="utf-8")
    contenido_nuevo = actualizar_texto_cloud_init(contenido_actual, bloque_unidades)

    if contenido_nuevo == contenido_actual:
        print("cloud-init.yaml y las unidades coinciden")
        return

    if solo_revisar:
        sys.exit("diFERENCIA QUE corre supervision/empacar-unidades.py")
    ARCHIVO_CLOUD_INIT.write_text(contenido_nuevo, encoding="utf-8")
    print("cloud-init.yaml SE ACTUALIZÓ")

if __name__ == "__main__":
    main()
