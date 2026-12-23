from dataclasses import dataclass


@dataclass(frozen=True)
class DatosLibro:
    """Objeto de valor: datos de un libro obtenidos de un catálogo externo.

    Es inmutable y solo describe lo que el catálogo sabe; no es un Libro de la
    biblioteca. Género, total de páginas y portada pueden faltar.
    """

    titulo: str
    autor: str
    id_externo: str
    genero: str | None = None
    total_paginas: int | None = None
    portada_url: str | None = None
