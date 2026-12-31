from datetime import UTC, datetime

from dominio.models_nota import NotaSesion
from dominio.models_sesion import EstadoSesion, SesionLectura
from dominio.puertos.repositorio_notas import RepositorioNotas


class ServicioNotasSesion:
    """Reglas de las notas privadas de las sesiones de lectura."""

    def __init__(self, repo_notas: RepositorioNotas):
        self.repo_notas = repo_notas

    def validar_nota_opcional(self, texto: str | None) -> None:
        """Comprueba la nota antes de guardar la sesión. Un texto vacío es "sin nota".

        Lanza ValueError si hay texto y no es válido.
        """
        if (texto or "").strip():
            NotaSesion(sesion_id="", usuario_id="", texto=texto)

    def agregar_nota_opcional(self, sesion: SesionLectura, texto: str | None) -> str:
        """Anota una sesión recién guardada. No lanza errores: la sesión ya está a salvo.

        Devuelve el texto a sumar al aviso ("" si no había nota).
        """
        if not (texto or "").strip():
            return ""
        try:
            self.agregar_nota(sesion, texto)
        except Exception:  # noqa: BLE001 - el dominio no conoce los errores de la base
            return " La nota no se pudo guardar."
        return " Nota guardada."

    def agregar_nota(self, sesion: SesionLectura, texto: str) -> NotaSesion:
        """Crea y guarda la nota de una sesión ya guardada.

        Lanza ValueError (mensaje legible) si la sesión no está guardada, el texto
        no es válido o la sesión ya tiene nota.
        """
        if sesion.estado != EstadoSesion.GUARDADA:
            raise ValueError("Solo se puede anotar una sesión guardada.")

        nota = NotaSesion(
            sesion_id=sesion.id_sesion, usuario_id=sesion.usuario_id, texto=texto
        )
        if not self.repo_notas.guardar_nota(nota):
            raise ValueError("Esta sesión ya tiene una nota.")
        return nota

    def editar_nota(self, nota: NotaSesion, texto: str) -> bool:
        """Cambia el texto. Devuelve False si la nota fue borrada.

        Lanza ValueError si el texto no es válido. `nota` solo cambia si se guardó.
        """
        editada = NotaSesion(
            id_nota=nota.id_nota,
            sesion_id=nota.sesion_id,
            usuario_id=nota.usuario_id,
            texto=texto,
        )
        if not self.repo_notas.guardar_nota(editada):
            return False
        nota.cambiar_texto(editada.texto)
        return True

    def borrar_nota(self, id_nota: str) -> bool:
        return self.repo_notas.borrar_nota(id_nota)

    def obtener_notas(self, libro_id: str) -> list[NotaSesion]:
        return self.repo_notas.obtener_notas(libro_id)

    def obtener_notas_con_sesion(
        self, libro_id: str, sesiones: list[SesionLectura]
    ) -> list[tuple[NotaSesion, SesionLectura]]:
        """Cada nota visible del libro con su sesión, de la sesión más antigua
        a la más reciente."""
        por_id = {s.id_sesion: s for s in sesiones}
        pares = [
            (n, por_id[n.sesion_id])
            for n in self.obtener_notas(libro_id)
            if n.sesion_id in por_id
        ]
        pares.sort(key=lambda p: p[1].inicio_utc or datetime.min.replace(tzinfo=UTC))
        return pares

    def tiene_nota(self, sesion: SesionLectura) -> bool:
        return any(
            n.sesion_id == sesion.id_sesion for n in self.obtener_notas(sesion.libro_id)
        )
