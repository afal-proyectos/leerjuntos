from collections.abc import Iterable

from dominio.models_datos_libro import DatosLibro
from dominio.puertos.catalogo_libros import CatalogoLibros, CatalogoNoDisponible


class CatalogoMemoria(CatalogoLibros):
    """Catálogo falso para pruebas: sin red. Con `error` simula un catálogo caído."""

    def __init__(self, libros: Iterable[DatosLibro] = (), error: str | None = None):
        self._libros = list(libros)
        self._error = error

    def buscar(self, texto: str) -> list[DatosLibro]:
        if self._error:
            raise CatalogoNoDisponible(self._error)
        clave = texto.strip().casefold()
        if not clave:
            return []
        return [
            libro
            for libro in self._libros
            if clave in libro.titulo.casefold() or clave in libro.autor.casefold()
        ][:10]
