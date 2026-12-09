from dominio.models_grupo import Grupo
from dominio.models_mensaje import Mensaje
from dominio.models_miembro import MiembroGrupo
from dominio.puertos.repositorio_grupos import RepositorioGrupos
from dominio.puertos.repositorio_mensajes import RepositorioMensajes


class GestorGrupos:
    """Servicio de dominio para gestionar comunidades, tableros cruzados y chat grupal."""

    def __init__(
        self, repo_grupos: RepositorioGrupos, repo_mensajes: RepositorioMensajes
    ):
        self.repo_grupos = repo_grupos
        self.repo_mensajes = repo_mensajes

    def crear_grupo(self, nombre: str, admin_id: str) -> tuple[bool, str, Grupo | None]:
        nombre = nombre.strip()
        if not nombre:
            return False, "El nombre del grupo no puede estar vacío.", None

        grupo = Grupo(nombre=nombre, admin_id=admin_id)

        # Guardar grupo e inscribir al administrador como primer miembro
        if self.repo_grupos.crear_grupo(grupo):
            miembro_admin = MiembroGrupo(id_grupo=grupo.id_grupo, id_usuario=admin_id)
            self.repo_grupos.agregar_miembro_grupo(miembro_admin)
            return (
                True,
                f"¡Grupo '{grupo.nombre}' creado con código {grupo.codigo_acceso}!",
                grupo,
            )

        return False, "Error al crear el grupo.", None

    def unirse_a_grupo(
        self, codigo_acceso: str, id_usuario: str
    ) -> tuple[bool, str, Grupo | None]:
        codigo_acceso = codigo_acceso.strip().upper()
        grupo = self.repo_grupos.obtener_grupo_por_codigo(codigo_acceso)

        if not grupo:
            return False, "El código de acceso no es válido.", None

        miembros_ids = self.repo_grupos.obtener_miembros_grupo(grupo.id_grupo)
        if id_usuario in miembros_ids:
            return False, "Ya eres miembro de este grupo.", grupo

        miembro = MiembroGrupo(id_grupo=grupo.id_grupo, id_usuario=id_usuario)
        self.repo_grupos.agregar_miembro_grupo(miembro)
        return True, f"¡Te has unido exitosamente a '{grupo.nombre}'!", grupo

    def enviar_mensaje(
        self, grupo_id: str, usuario_id: str, texto_o_sticker: str, tipo: str = "TEXTO"
    ) -> bool:
        mensaje = Mensaje(
            grupo_id=grupo_id,
            usuario_id=usuario_id,
            informacion=texto_o_sticker,
            tipo=tipo,
        )
        return self.repo_mensajes.guardar_mensaje(mensaje)

    def obtener_chat_grupo(self, grupo_id: str) -> list[Mensaje]:
        return self.repo_mensajes.obtener_mensajes_grupo(grupo_id)

    def moderar_eliminar_mensaje(
        self, id_mensaje: str, usuario_solicitante_id: str, grupo_id: str
    ) -> tuple[bool, str]:
        """Solo el Administrador del grupo puede borrar mensajes (HU-4.3)."""
        grupos = self.repo_grupos.obtener_grupos_usuario(usuario_solicitante_id)
        es_admin = any(
            g.id_grupo == grupo_id and g.admin_id == usuario_solicitante_id
            for g in grupos
        )

        if not es_admin:
            return (
                False,
                "Solo el Administrador del grupo puede moderar o eliminar mensajes.",
            )

        if self.repo_mensajes.eliminar_mensaje(id_mensaje):
            return True, "Mensaje eliminado por el moderador."
        return False, "No se pudo eliminar el mensaje."
