from collections.abc import Callable
from datetime import UTC, datetime

from dominio.models_libro import Libro
from dominio.puertos.repositorio_libros import RepositorioLibros

from persistencia.sqlite.conexion import transaccion

_SELECT_LIBRO = (
    "SELECT id_libro, usuario_id, titulo, autor, genero, total_paginas, portada_url "
    "FROM libros "
)


def _a_libro(fila: tuple) -> Libro:
    """Única función que convierte una fila de `libros` en la entidad Libro."""
    id_libro, usuario_id, titulo, autor, genero, total_paginas, portada_url = fila
    return Libro(
        id_libro=id_libro,
        usuario_id=usuario_id,
        titulo=titulo,
        autor=autor,
        genero=genero,
        total_paginas=total_paginas,
        portada_url=portada_url,
    )


def _ahora_utc() -> datetime:
    return datetime.now(UTC)


class RepositorioLibrosSQLite(RepositorioLibros):
    """Adaptador SQLite del puerto de libros (borrado lógico con deleted_at)."""

    def __init__(self, db_path: str, reloj: Callable[[], datetime] = _ahora_utc):
        self._db_path = db_path
        self._reloj = reloj  # inyectable para que las pruebas controlen updated_at

    def _marca(self) -> str:
        return self._reloj().isoformat()

    def guardar_libro(self, libro: Libro) -> bool:
        with transaccion(self._db_path) as conn:
            conn.execute(
                "INSERT INTO libros (id_libro, usuario_id, titulo, autor, genero, "
                "total_paginas, portada_url, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?) "
                "ON CONFLICT (id_libro) DO UPDATE SET usuario_id = excluded.usuario_id, "
                "titulo = excluded.titulo, autor = excluded.autor, genero = excluded.genero, "
                "total_paginas = excluded.total_paginas, portada_url = excluded.portada_url, "
                "updated_at = excluded.updated_at",
                (
                    libro.id_libro,
                    libro.usuario_id,
                    libro.titulo,
                    libro.autor,
                    libro.genero,
                    libro.total_paginas,
                    libro.portada_url,
                    self._marca(),
                ),
            )
        return True

    def obtener_libros(self, usuario_id: str) -> list[Libro]:
        with transaccion(self._db_path) as conn:
            filas = conn.execute(
                _SELECT_LIBRO
                + "WHERE usuario_id = ? AND deleted_at IS NULL ORDER BY rowid",
                (usuario_id,),
            ).fetchall()
        return [_a_libro(fila) for fila in filas]

    def obtener_libro_por_id(self, id_libro: str) -> Libro | None:
        with transaccion(self._db_path) as conn:
            fila = conn.execute(
                _SELECT_LIBRO + "WHERE id_libro = ? AND deleted_at IS NULL",
                (id_libro,),
            ).fetchone()
        return _a_libro(fila) if fila else None

    def editar_libro(self, libro: Libro) -> bool:
        with transaccion(self._db_path) as conn:
            cursor = conn.execute(
                "UPDATE libros SET titulo = ?, autor = ?, genero = ?, total_paginas = ?, "
                "portada_url = ?, updated_at = ? WHERE id_libro = ? AND deleted_at IS NULL",
                (
                    libro.titulo,
                    libro.autor,
                    libro.genero,
                    libro.total_paginas,
                    libro.portada_url,
                    self._marca(),
                    libro.id_libro,
                ),
            )
        return cursor.rowcount > 0

    def borrar_libro(self, id_libro: str) -> bool:
        marca = self._marca()
        with transaccion(self._db_path) as conn:
            cursor = conn.execute(
                "UPDATE libros SET deleted_at = ?, updated_at = ? "
                "WHERE id_libro = ? AND deleted_at IS NULL",
                (marca, marca, id_libro),
            )
        return cursor.rowcount > 0
