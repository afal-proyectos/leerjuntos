from abc import ABC, abstractmethod

from dominio.models_nota import NotaSesion


class RepositorioNotas(ABC):
    """Puerto de persistencia de NotaSesion (una nota activa por sesión)."""

    @abstractmethod
    def guardar_nota(self, nota: NotaSesion) -> bool:
        """Crea la nota o, si su id ya existe, actualiza su texto (la sesión y el
        usuario no cambian).

        Devuelve: True si se persistió; False si la nota está borrada (no se
        revive) o si la sesión ya tiene otra nota activa.
        """

    @abstractmethod
    def obtener_notas(self, libro_id: str) -> list[NotaSesion]:
        """Notas activas de sesiones activas de un libro activo, en orden de creación.

        Devuelve: lista, vacía si no hay notas o el libro no existe o está borrado.
        """

    @abstractmethod
    def borrar_nota(self, id_nota: str) -> bool:
        """Borrado lógico: la nota deja de aparecer en las consultas.

        Devuelve: True si se borró, False si no existe o ya estaba borrada.
        """
