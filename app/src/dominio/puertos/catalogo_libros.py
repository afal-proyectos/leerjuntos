from abc import ABC, abstractmethod

from dominio.models_datos_libro import DatosLibro


class CatalogoNoDisponible(Exception):
    """El catálogo no pudo responder (sin conexión, tiempo agotado o error del servicio).

    El mensaje es legible y puede mostrarse al lector tal cual.
    """


class CatalogoLibros(ABC):
    """Puerto de consulta de datos de libros en una fuente externa."""

    @abstractmethod
    def buscar(self, texto: str) -> list[DatosLibro]:
        """Busca libros por título o autor (hasta 10 resultados).

        Recibe: el texto escrito por el lector.
        Devuelve: lista de DatosLibro, vacía si no hay resultados o el texto está en
        blanco. Género, total de páginas y portada pueden venir vacíos.
        Lanza: CatalogoNoDisponible si no hay conexión o el servicio falla.
        """
