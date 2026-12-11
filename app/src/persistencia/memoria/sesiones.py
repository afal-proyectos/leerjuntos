import copy
from collections.abc import Iterable

from dominio.models_sesion import SesionLectura
from dominio.puertos.repositorio_libros import RepositorioLibros
from dominio.puertos.repositorio_sesiones import RepositorioSesiones


class RepositorioSesionesMemoria(RepositorioSesiones):
    """Adaptador en memoria del puerto de sesiones, para pruebas (sin disco ni red).

    Si se le pasa un repositorio de libros, oculta las sesiones de libros borrados o
    inexistentes, igual que el adaptador SQLite.
    """

    def __init__(
        self,
        sesiones: Iterable[SesionLectura] = (),
        repo_libros: RepositorioLibros | None = None,
    ):
        self._repo_libros = repo_libros
        self._sesiones: dict[str, SesionLectura] = {}
        self._borradas: set[str] = set()
        for sesion in sesiones:
            self.registrar_sesion(sesion)

    def _libro_visible(self, libro_id: str) -> bool:
        if self._repo_libros is None:
            return True
        return self._repo_libros.obtener_libro_por_id(libro_id) is not None

    def _activas(self) -> list[SesionLectura]:
        return [
            s
            for s in self._sesiones.values()
            if s.id_sesion not in self._borradas and self._libro_visible(s.libro_id)
        ]

    def registrar_sesion(self, sesion: SesionLectura) -> bool:
        self._sesiones[sesion.id_sesion] = copy.deepcopy(sesion)
        return True

    def obtener_sesiones(self, libro_id: str) -> list[SesionLectura]:
        return [copy.deepcopy(s) for s in self._activas() if s.libro_id == libro_id]

    def obtener_sesiones_por_usuario(self, usuario_id: str) -> list[SesionLectura]:
        return [copy.deepcopy(s) for s in self._activas() if s.usuario_id == usuario_id]

    def borrar_sesion(self, id_sesion: str) -> bool:
        if id_sesion not in self._sesiones or id_sesion in self._borradas:
            return False
        self._borradas.add(id_sesion)
        return True
