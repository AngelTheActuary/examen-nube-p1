# Autor: Omega
# Fecha: 2026-12-18
# Propósito: Pruebas para ha cer una revisión si /carga va rehacer datos inválidos

import pytest
import app as inventario

# Aquí estarán los casos de pruebas con YAML
# tuve problemas al no poner muchos espacios despues de sku y antes de cantidad, por eso puse un espacio y un tab
CARGAS_INVALIDAS = {
	"cantidad_negativa": "items:\n  - sku: A1\n    cantidad: -5\n",
	"cantidad_texto": "items:\n  - sku: A1\n    cantidad: muchos\n",
	"items_no_lista": "items: hola\n",
	"sku_numero": "items:\n  - sku: 123\n    cantidad: 5\n",
	"sin_items": "producto: A1\n",
	"yaml_roto": "items: [",
	"objeto_python": "!!python/object/apply:os.getcwd []\n",
        "cantidad_booleana": "items:\n  - sku: A1\n    cantidad: true\n",
}

# Parametize va servur para no copiar la misma prueba 7 veces
@pytest.mark.parametrize("cuerpo", CARGAS_INVALIDAS.values(), ids=CARGAS_INVALIDAS.keys())
def test_p1_carga_invalida(cliente, cuerpo):
	respuesta=cliente.post(
		"/carga",
		data=cuerpo,
		headers={"X-Api-Key": inventario.API_KEY},
		content_type="application/yaml",
	)
	# Va a regresar 400 en regresar
	assert respuesta.status_code==400
