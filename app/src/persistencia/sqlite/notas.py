from collections.abc import Callable
from datetime import UTC, datetime

from dominio.models_nota import NotaSesion
from dominio.puertos.repositorio_notas import RepositorioNotas

from persistencia.sqlite.conexion import transaccion


def _a_nota(fila: tuple) -> NotaSesion:
    """Única función que convierte una fila de `notas_sesion` en NotaSesion."""
    id_nota, sesion_id, usuario_id, texto = fila
    return NotaSesion(
        id_nota=id_nota, sesion_id=sesion_id, usuario_id=usuario_id, texto=texto
    )


def _ahora_utc() -> datetime:
    return datetime.now(UTC)


class RepositorioNotasSQLite(RepositorioNotas):
    """Adaptador SQLite del puerto de notas (borrado lógico con deleted_at)."""

    def __init__(self, db_path: str, reloj: Callable[[], datetime] = _ahora_utc):
        self._db_path = db_path
        self._reloj = reloj  # inyectable para que las pruebas controlen updated_at

    def _marca(self) -> str:
        return self._reloj().isoformat()

    def guardar_nota(self, nota: NotaSesion) -> bool:
        with transaccion(self._db_path) as conn:
            existente = conn.execute(
                "SELECT deleted_at FROM notas_sesion WHERE id_nota = ?",
                (nota.id_nota,),
            ).fetchone()
            if existente:
                if existente[0] is not None:
                    return False  # borrada: no se revive
                conn.execute(
                    "UPDATE notas_sesion SET texto = ?, updated_at = ? "
                    "WHERE id_nota = ?",
                    (nota.texto, self._marca(), nota.id_nota),
                )
                return True
            ocupada = conn.execute(
                "SELECT 1 FROM notas_sesion WHERE sesion_id = ? AND deleted_at IS NULL",
                (nota.sesion_id,),
            ).fetchone()
            if ocupada:
                return False  # la sesión ya tiene otra nota
            conn.execute(
                "INSERT INTO notas_sesion (id_nota, sesion_id, usuario_id, texto, "
                "updated_at) VALUES (?, ?, ?, ?, ?)",
                (
                    nota.id_nota,
                    nota.sesion_id,
                    nota.usuario_id,
                    nota.texto,
                    self._marca(),
                ),
            )
        return True

    def obtener_notas(self, libro_id: str) -> list[NotaSesion]:
        with transaccion(self._db_path) as conn:
            filas = conn.execute(
                "SELECT n.id_nota, n.sesion_id, n.usuario_id, n.texto "
                "FROM notas_sesion n "
                "JOIN sesiones_lectura s ON s.id_sesion = n.sesion_id "
                "JOIN libros l ON l.id_libro = s.libro_id "
                "WHERE s.libro_id = ? AND n.deleted_at IS NULL "
                "AND s.deleted_at IS NULL AND l.deleted_at IS NULL "
                "ORDER BY n.rowid",
                (libro_id,),
            ).fetchall()
        return [_a_nota(fila) for fila in filas]

    def borrar_nota(self, id_nota: str) -> bool:
        marca = self._marca()
        with transaccion(self._db_path) as conn:
            cursor = conn.execute(
                "UPDATE notas_sesion SET deleted_at = ?, updated_at = ? "
                "WHERE id_nota = ? AND deleted_at IS NULL",
                (marca, marca, id_nota),
            )
        return cursor.rowcount > 0
