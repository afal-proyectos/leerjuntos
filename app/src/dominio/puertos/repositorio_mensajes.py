from abc import ABC, abstractmethod

from dominio.models_mensaje import Mensaje


class RepositorioMensajes(ABC):
    """Puerto de persistencia de los mensajes del chat grupal."""

    @abstractmethod
    def guardar_mensaje(self, mensaje: Mensaje) -> bool:
        """Persiste un mensaje. Devuelve: True si se guardó."""

    @abstractmethod
    def obtener_mensajes_grupo(self, grupo_id: str) -> list[Mensaje]:
        """Mensajes de un grupo, del más antiguo al más reciente.
        Lista vacía si no hay.
        """

    @abstractmethod
    def eliminar_mensaje(self, id_mensaje: str) -> bool:
        """Elimina un mensaje. Devuelve: True si se eliminó,
        False si no existía.
        """
