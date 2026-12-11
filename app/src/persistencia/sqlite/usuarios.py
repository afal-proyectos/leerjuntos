from collections.abc import Callable
from datetime import UTC, datetime

from dominio.models_usuario import Usuario, calcular_apodo_clave
from dominio.puertos.repositorio_usuarios import RepositorioUsuarios

from persistencia.sqlite.conexion import transaccion

_SELECT_USUARIO = (
    "SELECT id_usuario, email, apodo, clave_hash, rol, fecha_registro FROM usuarios "
)


def _a_usuario(fila: tuple) -> Usuario:
    """Única función que convierte una fila de `usuarios` en la entidad Usuario."""
    id_usuario, email, apodo, clave_hash, rol, fecha_registro = fila
    return Usuario(
        id_usuario=id_usuario,
        email=email,
        apodo=apodo,
        clave_hash=clave_hash,
        rol=rol,
        fecha_registro=fecha_registro,
    )


def _ahora_utc() -> datetime:
    return datetime.now(UTC)


class RepositorioUsuariosSQLite(RepositorioUsuarios):
    """Adaptador SQLite del puerto de usuarios. Solo guarda el hash de la contraseña."""

    def __init__(self, db_path: str, reloj: Callable[[], datetime] = _ahora_utc):
        self._db_path = db_path
        self._reloj = reloj  # inyectable para que las pruebas controlen updated_at

    def _marca(self) -> str:
        return self._reloj().isoformat()

    def guardar_usuario(self, usuario: Usuario) -> bool:
        with transaccion(self._db_path) as conn:
            repetido = conn.execute(
                "SELECT 1 FROM usuarios WHERE apodo_clave = ? AND id_usuario <> ?",
                (usuario.apodo_clave, usuario.id_usuario),
            ).fetchone()
            if repetido:
                return False  # otro usuario ya tiene ese apodo
            conn.execute(
                "INSERT INTO usuarios (id_usuario, email, apodo, apodo_clave, clave_hash, "
                "rol, fecha_registro, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?) "
                "ON CONFLICT (id_usuario) DO UPDATE SET email = excluded.email, "
                "apodo = excluded.apodo, apodo_clave = excluded.apodo_clave, "
                "clave_hash = excluded.clave_hash, rol = excluded.rol, "
                "updated_at = excluded.updated_at",
                (
                    usuario.id_usuario,
                    usuario.email,
                    usuario.apodo,
                    usuario.apodo_clave,
                    usuario.clave_hash,
                    usuario.rol,
                    usuario.fecha_registro,
                    self._marca(),
                ),
            )
        return True

    def obtener_usuario_por_apodo(self, apodo: str) -> Usuario | None:
        with transaccion(self._db_path) as conn:
            fila = conn.execute(
                _SELECT_USUARIO + "WHERE apodo_clave = ? AND deleted_at IS NULL",
                (calcular_apodo_clave(apodo),),
            ).fetchone()
        return _a_usuario(fila) if fila else None

    def obtener_usuario_por_id(self, id_usuario: str) -> Usuario | None:
        with transaccion(self._db_path) as conn:
            fila = conn.execute(
                _SELECT_USUARIO + "WHERE id_usuario = ? AND deleted_at IS NULL",
                (id_usuario,),
            ).fetchone()
        return _a_usuario(fila) if fila else None
