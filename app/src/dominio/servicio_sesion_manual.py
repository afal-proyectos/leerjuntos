from datetime import UTC, datetime, timedelta

from dominio.models_libro import Libro
from dominio.models_sesion import EstadoSesion, SesionLectura
from dominio.puertos.repositorio_libros import RepositorioLibros
from dominio.puertos.repositorio_sesiones import RepositorioSesiones


class ServicioSesionManual:
    """Registra sesiones de lectura ingresadas a mano (sin cronómetro)."""

    def __init__(
        self, repo_sesiones: RepositorioSesiones, repo_libros: RepositorioLibros
    ):
        self.repo_sesiones = repo_sesiones
        self.repo_libros = repo_libros

    def agregar_sesion(
        self,
        libro: Libro,
        usuario_id: str,
        pagina_inicio: int,
        pagina_fin: int,
        minutos: int,
    ) -> tuple[bool, str, SesionLectura | None]:
        # --- El libro debe seguir en la biblioteca (no borrado) ---
        libro_actual = self.repo_libros.obtener_libro_por_id(libro.id_libro)
        if libro_actual is None:
            return False, "El libro ya no está en tu biblioteca.", None
        libro = libro_actual  # usa el total de páginas vigente
        # --- Validaciones ---
        if pagina_inicio < 0 or pagina_inicio > libro.total_paginas:
            return (
                False,
                f"La página inicial debe estar entre 0 y {libro.total_paginas}.",
                None,
            )
        if pagina_fin <= pagina_inicio or pagina_fin > libro.total_paginas:
            return (
                False,
                f"La página final debe ser mayor que la inicial y no superar {libro.total_paginas}.",
                None,
            )
        if minutos <= 0:
            return False, "El tiempo de lectura debe ser mayor a cero.", None

        # --- Construcción: la sesión termina "ahora" y empezó hace `minutos` ---
        fin = datetime.now(UTC)
        inicio = fin - timedelta(minutes=minutos)

        sesion = SesionLectura(
            libro_id=libro.id_libro,
            usuario_id=usuario_id,
            pagina_inicio=pagina_inicio,
        )
        sesion.inicio_utc = inicio
        sesion.fin_utc = fin
        sesion.pagina_fin = pagina_fin
        sesion.minutos_pausa = 0.0
        sesion.estado = EstadoSesion.GUARDADA

        if not self.repo_sesiones.registrar_sesion(sesion):
            return False, "No se pudo guardar la sesión.", None

        paginas = sesion.calcular_paginas_leidas()
        return (
            True,
            f"Sesión manual guardada: {paginas} págs en {minutos} min.",
            sesion,
        )
