import uuid

MAX_CARACTERES_NOTA = 2000


def _limpiar_texto(texto: str) -> str:
    limpio = (texto or "").strip()
    if not limpio:
        raise ValueError("La nota no puede estar vacía.")
    if len(limpio) > MAX_CARACTERES_NOTA:
        raise ValueError(
            f"La nota no puede superar los {MAX_CARACTERES_NOTA} caracteres."
        )
    return limpio


class NotaSesion:
    """Nota de texto privada de una sesión de lectura.

    No guarda la posición: se calcula desde la sesión a la que pertenece.
    """

    def __init__(
        self,
        sesion_id: str,
        usuario_id: str,
        texto: str,
        id_nota: str | None = None,
    ):
        self.id_nota = id_nota if id_nota else str(uuid.uuid4())
        self.sesion_id = sesion_id
        self.usuario_id = usuario_id
        self._texto = _limpiar_texto(texto)

    @property
    def texto(self) -> str:
        return self._texto

    def cambiar_texto(self, texto: str) -> None:
        """Si el texto nuevo no es válido lanza ValueError y conserva el anterior."""
        self._texto = _limpiar_texto(texto)
