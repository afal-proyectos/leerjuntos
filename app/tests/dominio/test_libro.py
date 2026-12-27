import pytest
from dominio.models_libro import Libro, es_url_portada_valida


def crear_libro(total_paginas: int = 200) -> Libro:
    return Libro(
        usuario_id="u1",
        titulo="Quijote",
        autor="Cervantes",
        genero="Novela",
        total_paginas=total_paginas,
    )


@pytest.mark.parametrize("total", [0, -1, -500])
def test_rechaza_total_de_paginas_menor_o_igual_a_cero(total):
    with pytest.raises(ValueError, match="mayor a cero"):
        crear_libro(total_paginas=total)


@pytest.mark.parametrize(
    "pagina_actual, esperado",
    [
        (0, 0.0),  # sin avance
        (50, 25.0),  # valor intermedio (50 de 200)
        (200, 100.0),  # justo en el total
        (350, 100.0),  # por encima del total: se topa en 100
    ],
)
def test_porcentaje_de_avance(pagina_actual, esperado):
    libro = crear_libro(total_paginas=200)
    assert libro.calcular_porcentaje_avance(pagina_actual) == esperado


def test_porcentaje_con_pagina_negativa_es_cero():
    assert crear_libro().calcular_porcentaje_avance(-5) == 0.0


@pytest.mark.parametrize(
    "url", ["", "   ", "https://x.cl/p.jpg", "  HTTPS://x.cl/p.jpg "]
)
def test_url_de_portada_valida(url):
    assert es_url_portada_valida(url)


@pytest.mark.parametrize(
    "url",
    [
        "http://x.cl/p.jpg",
        "ftp://x.cl/p.jpg",
        "https://",
        "https://x .cl/p.jpg",
        "x.cl/p.jpg",
    ],
)
def test_url_de_portada_invalida(url):
    assert not es_url_portada_valida(url)
