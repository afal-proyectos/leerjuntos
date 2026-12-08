from abc import ABC, abstractmethod

from dominio.models_libro import Libro


class RepositorioLibros(ABC):
    """Puerto de persistencia del agregado Libro."""

    @abstractmethod
    def guardar_libro(self, libro: Libro) -> bool:
        """Crea el libro o, si su id ya existe, lo actualiza.

        Recibe: un Libro. Devuelve: True si se persistió.
        """

    @abstractmethod
    def obtener_libros(self, usuario_id: str) -> list[Libro]:
        """Libros activos (no borrados) de un usuario.

        Recibe: id del usuario. Devuelve: lista, vacía si no tiene libros.
        """

    @abstractmethod
    def obtener_libro_por_id(self, id_libro: str) -> Libro | None:
        """Busca un libro activo por su UUID.

        Devuelve: el Libro, o None si no existe o está borrado.
        """

    @abstractmethod
    def editar_libro(self, libro: Libro) -> bool:
        """Modifica título, autor, género, total de páginas y portada.

        No toca las sesiones del libro. Devuelve: True si se editó,
        False si el libro no existe o está borrado.
        """

    @abstractmethod
    def borrar_libro(self, id_libro: str) -> bool:
        """Borrado lógico: el libro deja de aparecer en las consultas.

        Devuelve: True si se borró, False si no existe o ya estaba borrado.
        """
