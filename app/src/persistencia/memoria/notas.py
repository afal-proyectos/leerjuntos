import copy
from collections.abc import Iterable

from dominio.models_nota import NotaSesion
from dominio.puertos.repositorio_notas import RepositorioNotas
from dominio.puertos.repositorio_sesiones import RepositorioSesiones


class RepositorioNotasMemoria(RepositorioNotas):
    """Adaptador en memoria del puerto de notas, para pruebas (sin disco ni red).

    Usa el repositorio de sesiones para saber cuáles notas siguen visibles.
    """

    def __init__(
        self,
        repo_sesiones: RepositorioSesiones,
        notas: Iterable[NotaSesion] = (),
    ):
        self._repo_sesiones = repo_sesiones
        self._notas: dict[str, NotaSesion] = {}
        self._borradas: set[str] = set()
        for nota in notas:
            self.guardar_nota(nota)

    def _activas(self) -> list[NotaSesion]:
        return [n for n in self._notas.values() if n.id_nota not in self._borradas]

    def guardar_nota(self, nota: NotaSesion) -> bool:
        if nota.id_nota in self._borradas:
            return False
        actual = self._notas.get(nota.id_nota)
        if actual:
            actual.cambiar_texto(nota.texto)
            return True
        if any(n.sesion_id == nota.sesion_id for n in self._activas()):
            return False
        self._notas[nota.id_nota] = copy.deepcopy(nota)
        return True

    def obtener_notas(self, libro_id: str) -> list[NotaSesion]:
        visibles = {s.id_sesion for s in self._repo_sesiones.obtener_sesiones(libro_id)}
        return [copy.deepcopy(n) for n in self._activas() if n.sesion_id in visibles]

    def borrar_nota(self, id_nota: str) -> bool:
        if id_nota not in self._notas or id_nota in self._borradas:
            return False
        self._borradas.add(id_nota)
        return True
