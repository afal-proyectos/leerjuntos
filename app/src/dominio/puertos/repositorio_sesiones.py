from abc import ABC, abstractmethod

from dominio.models_sesion import SesionLectura


class RepositorioSesiones(ABC):
    """Puerto de persistencia de SesionLectura.

    No declara "editar": las sesiones solo se agregan (brief, sección 9).
    No declara "obtener por algun iditentificador": Las sesiones, perosnales o de libros siempre se llamas en conjunto.
    """

    @abstractmethod
    def registrar_sesion(self, sesion: SesionLectura) -> bool:
        """Agrega una sesión; si su id ya existe, la reemplaza (la sesión
        se guarda al cerrarse, pasando de FINALIZADA a GUARDADA).

        Devuelve: True si se persistió.
        """

    @abstractmethod
    def obtener_sesiones(self, libro_id: str) -> list[SesionLectura]:
        """Sesiones activas de un libro activo.

        Devuelve: lista, vacía si no hay sesiones o si el libro no existe o está borrado.
        """

    @abstractmethod
    def obtener_sesiones_por_usuario(self, usuario_id: str) -> list[SesionLectura]:
        """Sesiones activas de los libros activos de un usuario.

        Devuelve: lista, vacía si no hay sesiones.
        """

    @abstractmethod
    def borrar_sesion(self, id_sesion: str) -> bool:
        """Borrado lógico: la sesión deja de contar en consultas y estadísticas.

        Devuelve: True si se borró, False si no existe o ya estaba borrada.
        """
