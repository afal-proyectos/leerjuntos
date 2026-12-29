import dataclasses
import json
from pathlib import Path

import pytest
from dominio.models_libro import Libro
from dominio.models_posicion import PosicionDeLectura, UnidadPosicion

RUTA = (
    Path(__file__).resolve().parents[3]
    / "contrato"
    / "vectores"
    / "posicion_de_lectura.json"
)
VECTORES = json.loads(RUTA.read_text(encoding="utf-8"))


def crear(caso):
    return PosicionDeLectura(
        caso["valor"], UnidadPosicion(caso["unidad"]), caso["total"]
    )


@pytest.mark.parametrize("caso", VECTORES["casos"], ids=lambda c: c["caso"])
def test_vectores_del_contrato(caso):
    esperado = caso["esperado"]
    if esperado.get("error"):
        with pytest.raises(ValueError):
            crear(caso)
        return

    porcentaje = crear(caso).como_porcentaje()
    if esperado["porcentaje"] is None:
        assert porcentaje is None
    else:
        assert porcentaje == pytest.approx(
            esperado["porcentaje"], abs=VECTORES["tolerancia"]
        )


def test_es_inmutable():
    posicion = PosicionDeLectura(10, UnidadPosicion.PAGINA, 100)
    with pytest.raises(dataclasses.FrozenInstanceError):
        posicion.valor = 20


@pytest.mark.parametrize("valor", [True, "10", None, float("nan"), float("inf")])
def test_rechaza_valores_que_no_son_numeros(valor):
    with pytest.raises(ValueError):
        PosicionDeLectura(valor, UnidadPosicion.PAGINA, 100)


@pytest.mark.parametrize("pagina, total", [(0, 200), (1, 3), (2, 3), (123, 457)])
def test_coincide_con_el_porcentaje_del_libro(pagina, total):
    libro = Libro(
        usuario_id="u1", titulo="T", autor="A", genero="", total_paginas=total
    )
    posicion = PosicionDeLectura(pagina, UnidadPosicion.PAGINA, total)
    # El libro redondea a 2 decimales; la posición entrega el valor exacto
    assert round(posicion.como_porcentaje(), 2) == libro.calcular_porcentaje_avance(
        pagina
    )
