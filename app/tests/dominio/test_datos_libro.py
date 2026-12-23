import dataclasses

import pytest
from dominio.models_datos_libro import DatosLibro


def test_es_inmutable():
    datos = DatosLibro(titulo="El Hobbit", autor="Tolkien", id_externo="/works/OL1W")
    with pytest.raises(dataclasses.FrozenInstanceError):
        datos.titulo = "Otro"


def test_los_datos_opcionales_son_none_por_defecto():
    datos = DatosLibro(titulo="El Hobbit", autor="Tolkien", id_externo="/works/OL1W")
    assert (datos.genero, datos.total_paginas, datos.portada_url) == (None, None, None)
