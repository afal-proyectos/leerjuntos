import http.client
import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest
from dominio.models_datos_libro import DatosLibro
from dominio.puertos.catalogo_libros import CatalogoNoDisponible
from externos.open_library import CatalogoOpenLibrary

FIXTURES = sorted(
    (Path(__file__).resolve().parents[1] / "fixtures").glob("open_library_*.json")
)

DOC_COMPLETO = {
    "key": "/works/OL1W",
    "title": "  El Hobbit ",
    "author_name": ["J. R. R. Tolkien", "Otro"],
    "number_of_pages_median": 310,
    "cover_i": 12345,
}


class Tiempo:
    """Reloj y pausa falsos: dormir() avanza el reloj sin esperar de verdad."""

    def __init__(self):
        self.ahora = 100.0
        self.pausas = []

    def reloj(self):
        return self.ahora

    def dormir(self, segundos):
        self.pausas.append(segundos)
        self.ahora += segundos


def respuesta(docs):
    return 200, json.dumps({"numFound": len(docs), "docs": docs}).encode("utf-8")


def catalogo(solicitud, tiempo=None):
    tiempo = tiempo or Tiempo()
    return CatalogoOpenLibrary(
        "contacto@proyecto.cl",
        solicitud=solicitud,
        reloj=tiempo.reloj,
        pausa=tiempo.dormir,
    )


def falla_con(error):
    def solicitud(*args):
        raise error

    return solicitud


def test_la_solicitud_lleva_consulta_campos_limite_user_agent_y_timeout():
    llamadas = []

    def solicitud(url, cabeceras, espera):
        llamadas.append((url, cabeceras, espera))
        return respuesta([])

    assert catalogo(solicitud).buscar("  el   hobbit ") == []

    ((url, cabeceras, espera),) = llamadas
    partes, params = urlparse(url), parse_qs(urlparse(url).query)
    assert (partes.scheme, partes.netloc) == ("https", "openlibrary.org")
    assert params["q"] == ["el hobbit"]
    assert params["limit"] == ["10"]
    assert "cover_i" in params["fields"][0] and "title" in params["fields"][0]
    assert "LeerJuntos" in cabeceras["User-Agent"]
    assert "contacto@proyecto.cl" in cabeceras["User-Agent"]
    assert 0 < espera <= 30
    assert "subject" not in params["fields"][0]  # solo los campos necesarios


def test_convierte_un_resultado_completo():
    (dato,) = catalogo(lambda *a: respuesta([DOC_COMPLETO])).buscar("hobbit")
    assert dato == DatosLibro(
        titulo="El Hobbit",
        autor="J. R. R. Tolkien",
        id_externo="/works/OL1W",
        total_paginas=310,
        portada_url="https://covers.openlibrary.org/b/id/12345-M.jpg",
    )


@pytest.mark.parametrize(
    "doc",
    [
        {"title": "X"},
        {
            "title": "X",
            "author_name": [],
            "number_of_pages_median": None,
            "cover_i": None,
        },
        {
            "title": "X",
            "author_name": "no es lista",
            "number_of_pages_median": "300",
            "cover_i": 0,
        },
        {"title": "X", "number_of_pages_median": 0},
        {"title": "X", "number_of_pages_median": True},
    ],
)
def test_campos_faltantes_o_raros_no_rompen_nada(doc):
    (dato,) = catalogo(lambda *a: respuesta([doc])).buscar("x")
    assert dato.autor == ""
    assert (dato.genero, dato.total_paginas, dato.portada_url) == (None, None, None)


def test_resultados_sin_titulo_se_omiten():
    docs = [{"author_name": ["A"]}, {"title": "  "}, "texto", None, {"title": "Bueno"}]
    resultado = catalogo(lambda *a: respuesta(docs)).buscar("x")
    assert [d.titulo for d in resultado] == ["Bueno"]


def test_devuelve_a_lo_mas_diez_resultados():
    docs = [{"title": f"Libro {i}"} for i in range(15)]
    assert len(catalogo(lambda *a: respuesta(docs)).buscar("x")) == 10


def test_sin_resultados_devuelve_lista_vacia():
    assert catalogo(lambda *a: respuesta([])).buscar("zzzz") == []


def test_texto_en_blanco_no_hace_ninguna_solicitud():
    llamadas = []
    catalogo(lambda *a: llamadas.append(a) or respuesta([])).buscar("   ")
    assert llamadas == []


@pytest.mark.parametrize(
    "solicitud",
    [
        falla_con(OSError("sin red")),
        falla_con(TimeoutError()),
        falla_con(http.client.IncompleteRead(b"")),
        lambda *a: (500, b""),
        lambda *a: (404, b""),
        lambda *a: (200, b"no es json"),
        lambda *a: (200, b"\xff\xfe"),
        lambda *a: (200, b"{}"),
        lambda *a: (200, b"[]"),
        lambda *a: (200, b'{"docs": "x"}'),
    ],
    ids=[
        "sin_red",
        "timeout",
        "http_roto",
        "500",
        "404",
        "no_json",
        "no_utf8",
        "sin_docs",
        "lista",
        "docs_no_lista",
    ],
)
def test_los_fallos_se_informan_como_catalogo_no_disponible(solicitud):
    with pytest.raises(CatalogoNoDisponible, match="catálogo"):
        catalogo(solicitud).buscar("x")


def test_respeta_un_segundo_entre_solicitudes():
    tiempo = Tiempo()
    cat = catalogo(lambda *a: respuesta([]), tiempo)

    cat.buscar("uno")
    cat.buscar("dos")
    assert tiempo.pausas == [pytest.approx(1.0)]

    tiempo.ahora += 5  # pasó tiempo de sobra: no hace falta esperar
    cat.buscar("tres")
    assert len(tiempo.pausas) == 1


@pytest.mark.parametrize("ruta", FIXTURES, ids=lambda r: r.stem)
def test_el_mapeo_es_fiel_a_cada_resultado_real(ruta):
    cuerpo = ruta.read_bytes()
    docs = json.loads(cuerpo)["docs"]
    con_titulo = [
        d for d in docs if isinstance(d.get("title"), str) and d["title"].strip()
    ]

    resultados = catalogo(lambda *a: (200, cuerpo)).buscar("lo que sea")

    assert len(resultados) == len(con_titulo) <= 10
    for doc, dato in zip(con_titulo, resultados):
        assert isinstance(dato, DatosLibro)
        assert dato.titulo == doc["title"].strip()
        assert (dato.autor == "") == (not doc.get("author_name"))
        assert (dato.total_paginas is None) == (not doc.get("number_of_pages_median"))
        assert (dato.portada_url is None) == (not doc.get("cover_i"))


def test_no_usa_las_materias_como_genero():
    doc = {"title": "X", "subject": ["Fantasy", "Elves"]}
    (dato,) = catalogo(lambda *a: respuesta([doc])).buscar("x")
    assert dato.genero is None
