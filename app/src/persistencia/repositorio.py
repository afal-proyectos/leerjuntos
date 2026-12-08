"""OBSOLETO: usar los puertos de dominio/puertos/. Se elimina en HU-0.11."""

import warnings

from dominio.puertos.repositorio_grupos import RepositorioGrupos
from dominio.puertos.repositorio_libros import RepositorioLibros
from dominio.puertos.repositorio_mensajes import RepositorioMensajes
from dominio.puertos.repositorio_sesiones import RepositorioSesiones
from dominio.puertos.repositorio_usuarios import RepositorioUsuarios

warnings.warn(
    "IRepositorioDatos está obsoleto; usa los puertos de dominio.puertos",
    DeprecationWarning,
    stacklevel=2,
)


class IRepositorioDatos(
    RepositorioLibros,
    RepositorioSesiones,
    RepositorioUsuarios,
    RepositorioGrupos,
    RepositorioMensajes,
):
    """Alias temporal: une los cinco puertos para que los repos actuales
    (JSON, Supabase, híbrido) sigan funcionando hasta tener adaptadores nuevos.
    """

    # Métodos nuevos del sprint: aún sin implementar en los repos antiguos.
    def editar_libro(self, libro) -> bool:
        raise NotImplementedError

    def borrar_libro(self, id_libro: str) -> bool:
        raise NotImplementedError

    def obtener_sesiones_por_usuario(self, usuario_id: str) -> list:
        raise NotImplementedError

    def borrar_sesion(self, id_sesion: str) -> bool:
        raise NotImplementedError
