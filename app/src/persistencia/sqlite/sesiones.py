from collections.abc import Callable
from datetime import UTC, datetime

from dominio.models_sesion import EstadoSesion, SesionLectura
from dominio.puertos.repositorio_sesiones import RepositorioSesiones

from persistencia.sqlite.conexion import transaccion

# Solo sesiones de libros activos: al borrar un libro, sus sesiones dejan de verse.
_SELECT_SESION = (
    "SELECT s.id_sesion, s.libro_id, s.usuario_id, s.pagina_inicio, s.pagina_fin, "
    "s.inicio_utc, s.fin_utc, s.minutos_pausa, s.estado FROM sesiones_lectura s "
    "JOIN libros l ON l.id_libro = s.libro_id "
)


def _a_texto(fecha: datetime | None) -> str | None:
    """datetime con zona -> texto ISO 8601 en UTC. Rechaza fechas sin zona horaria."""
    if fecha is None:
        return None
    if fecha.tzinfo is None:
        raise ValueError("La fecha de la sesión debe tener zona horaria (UTC).")
    return fecha.astimezone(UTC).isoformat()


def _a_fecha(texto: str | None) -> datetime | None:
    """Texto ISO 8601 -> datetime con zona UTC."""
    return datetime.fromisoformat(texto).astimezone(UTC) if texto else None


def _a_sesion(fila: tuple) -> SesionLectura:
    """Única función que convierte una fila de `sesiones_lectura` en SesionLectura."""
    (
        id_sesion,
        libro_id,
        usuario_id,
        pagina_inicio,
        pagina_fin,
        inicio_utc,
        fin_utc,
        minutos_pausa,
        estado,
    ) = fila
    sesion = SesionLectura(
        id_sesion=id_sesion,
        libro_id=libro_id,
        usuario_id=usuario_id,
        pagina_inicio=pagina_inicio,
    )
    sesion.pagina_fin = pagina_fin
    sesion.inicio_utc = _a_fecha(inicio_utc)
    sesion.fin_utc = _a_fecha(fin_utc)
    sesion.minutos_pausa = minutos_pausa
    sesion.estado = EstadoSesion(estado)
    return sesion


def _ahora_utc() -> datetime:
    return datetime.now(UTC)


class RepositorioSesionesSQLite(RepositorioSesiones):
    """Adaptador SQLite del puerto de sesiones (solo se agregan; borrado lógico)."""

    def __init__(self, db_path: str, reloj: Callable[[], datetime] = _ahora_utc):
        self._db_path = db_path
        self._reloj = reloj  # inyectable para que las pruebas controlen updated_at

    def _marca(self) -> str:
        return self._reloj().isoformat()

    def registrar_sesion(self, sesion: SesionLectura) -> bool:
        with transaccion(self._db_path) as conn:
            conn.execute(
                "INSERT INTO sesiones_lectura (id_sesion, libro_id, usuario_id, "
                "pagina_inicio, pagina_fin, inicio_utc, fin_utc, minutos_pausa, estado, "
                "updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?) "
                "ON CONFLICT (id_sesion) DO UPDATE SET libro_id = excluded.libro_id, "
                "usuario_id = excluded.usuario_id, pagina_inicio = excluded.pagina_inicio, "
                "pagina_fin = excluded.pagina_fin, inicio_utc = excluded.inicio_utc, "
                "fin_utc = excluded.fin_utc, minutos_pausa = excluded.minutos_pausa, "
                "estado = excluded.estado, updated_at = excluded.updated_at",
                (
                    sesion.id_sesion,
                    sesion.libro_id,
                    sesion.usuario_id,
                    sesion.pagina_inicio,
                    sesion.pagina_fin,
                    _a_texto(sesion.inicio_utc),
                    _a_texto(sesion.fin_utc),
                    sesion.minutos_pausa,
                    sesion.estado.value,
                    self._marca(),
                ),
            )
        return True

    def obtener_sesiones(self, libro_id: str) -> list[SesionLectura]:
        with transaccion(self._db_path) as conn:
            filas = conn.execute(
                _SELECT_SESION
                + "WHERE s.libro_id = ? AND s.deleted_at IS NULL AND l.deleted_at IS NULL "
                "ORDER BY s.rowid",
                (libro_id,),
            ).fetchall()
        return [_a_sesion(fila) for fila in filas]

    def obtener_sesiones_por_usuario(self, usuario_id: str) -> list[SesionLectura]:
        with transaccion(self._db_path) as conn:
            filas = conn.execute(
                _SELECT_SESION
                + "WHERE s.usuario_id = ? AND s.deleted_at IS NULL AND l.deleted_at IS NULL "
                "ORDER BY s.rowid",
                (usuario_id,),
            ).fetchall()
        return [_a_sesion(fila) for fila in filas]

    def borrar_sesion(self, id_sesion: str) -> bool:
        marca = self._marca()
        with transaccion(self._db_path) as conn:
            cursor = conn.execute(
                "UPDATE sesiones_lectura SET deleted_at = ?, updated_at = ? "
                "WHERE id_sesion = ? AND deleted_at IS NULL",
                (marca, marca, id_sesion),
            )
        return cursor.rowcount > 0
