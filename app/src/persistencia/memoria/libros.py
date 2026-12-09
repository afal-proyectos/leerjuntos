import copy
from collections.abc import Iterable

from dominio.models_libro import Libro
from dominio.puertos.repositorio_libros import RepositorioLibros


class RepositorioLibrosMemoria(RepositorioLibros):
    """Adaptador en memoria del puerto de libros, para pruebas (sin disco ni red)."""

    def __init__(self, libros: Iterable[Libro] = ()):
        self._libros: dict[str, Libro] = {}
        self._borrados: set[str] = set()
        for libro in libros:
            self.guardar_libro(libro)

    def _activo(self, id_libro: str) -> bool:
        return id_libro in self._libros and id_libro not in self._borrados

    def guardar_libro(self, libro: Libro) -> bool:
        self._libros[libro.id_libro] = copy.deepcopy(libro)
        return True

    def obtener_libros(self, usuario_id: str) -> list[Libro]:
        return [
            copy.deepcopy(libro)
            for libro in self._libros.values()
            if libro.usuario_id == usuario_id and libro.id_libro not in self._borrados
        ]

    def obtener_libro_por_id(self, id_libro: str) -> Libro | None:
        if not self._activo(id_libro):
            return None
        return copy.deepcopy(self._libros[id_libro])

    def editar_libro(self, libro: Libro) -> bool:
        if not self._activo(libro.id_libro):
            return False
        self._libros[libro.id_libro] = copy.deepcopy(libro)
        return True

    def borrar_libro(self, id_libro: str) -> bool:
        if not self._activo(id_libro):
            return False
        self._borrados.add(id_libro)
        return True
