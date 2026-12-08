from abc import ABC, abstractmethod

from dominio.models_grupo import Grupo
from dominio.models_miembro import MiembroGrupo


class RepositorioGrupos(ABC):
    """Puerto de persistencia de Grupo y sus miembros."""

    @abstractmethod
    def crear_grupo(self, grupo: Grupo) -> bool:
        """Persiste un grupo nuevo. Devuelve: True si se guardó."""

    @abstractmethod
    def obtener_grupo_por_codigo(self, codigo_acceso: str) -> Grupo | None:
        """Busca un grupo por su código (sin distinguir mayúsculas).

        Devuelve: el Grupo, o None si el código no existe.
        """

    @abstractmethod
    def obtener_grupos_usuario(self, id_usuario: str) -> list[Grupo]:
        """Grupos a los que pertenece el usuario. Lista vacía si ninguno."""

    @abstractmethod
    def agregar_miembro_grupo(self, miembro: MiembroGrupo) -> bool:
        """Inscribe a un usuario en un grupo. Si ya era miembro no duplica
        y devuelve True.
        """

    @abstractmethod
    def obtener_miembros_grupo(self, id_grupo: str) -> list[str]:
        """Ids de usuario de los miembros del grupo. Lista vacía si no hay."""
