from abc import ABC, abstractmethod


class AlmacenPortadas(ABC):
    """Puerto de guardado local de las portadas de los libros."""

    @abstractmethod
    def guardar(self, id_libro: str, url: str) -> str | None:
        """Descarga la imagen de `url` y la guarda para el libro (reemplaza la anterior).

        Devuelve: la ruta local, o None si no se pudo (URL que no es https, sin red,
        el contenido no es una imagen, demasiado grande...). Nunca lanza por fallos
        de red o de disco: la portada es opcional.
        """

    @abstractmethod
    def obtener(self, id_libro: str) -> str | None:
        """Ruta local de la portada guardada, o None si no hay."""

    @abstractmethod
    def quitar(self, id_libro: str) -> None:
        """Elimina la portada guardada del libro, si existe."""
