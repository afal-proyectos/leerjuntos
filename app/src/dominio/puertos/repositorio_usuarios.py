from abc import ABC, abstractmethod

from dominio.models_usuario import Usuario


class RepositorioUsuarios(ABC):
    """Puerto de persistencia del agregado Usuario.
    Los usuarios aún no se pueden editar ni elimar [esto ultimo está bien]
    """

    @abstractmethod
    def guardar_usuario(self, usuario: Usuario) -> bool:
        """Crea el usuario o actualiza el existente (mismo id_usuario).

        Devuelve: True si se persistió; False si otro usuario ya tiene
        ese apodo (sin distinguir mayúsculas).
        """

    @abstractmethod
    def obtener_usuario_por_apodo(self, apodo: str) -> Usuario | None:
        """Busca por apodo sin distinguir mayúsculas.

        Devuelve: el Usuario, o None si no existe.
        """

    @abstractmethod
    def obtener_usuario_por_id(self, id_usuario: str) -> Usuario | None:
        """Busca por UUID. Devuelve: el Usuario, o None si no existe."""
