import copy
from collections.abc import Iterable

from dominio.models_usuario import Usuario, calcular_apodo_clave
from dominio.puertos.repositorio_usuarios import RepositorioUsuarios


class RepositorioUsuariosMemoria(RepositorioUsuarios):
    """Adaptador en memoria del puerto de usuarios, para pruebas (sin disco ni red)."""

    def __init__(self, usuarios: Iterable[Usuario] = ()):
        self._usuarios: dict[str, Usuario] = {}
        for usuario in usuarios:
            self.guardar_usuario(usuario)

    def _buscar_apodo(self, apodo: str) -> Usuario | None:
        clave = calcular_apodo_clave(apodo)
        for usuario in self._usuarios.values():
            if usuario.apodo_clave == clave:
                return usuario
        return None

    def guardar_usuario(self, usuario: Usuario) -> bool:
        existente = self._buscar_apodo(usuario.apodo)
        if existente and existente.id_usuario != usuario.id_usuario:
            return False  # apodo repetido (sin distinguir mayúsculas)
        self._usuarios[usuario.id_usuario] = copy.deepcopy(usuario)
        return True

    def obtener_usuario_por_apodo(self, apodo: str) -> Usuario | None:
        usuario = self._buscar_apodo(apodo)
        return copy.deepcopy(usuario) if usuario else None

    def obtener_usuario_por_id(self, id_usuario: str) -> Usuario | None:
        usuario = self._usuarios.get(id_usuario)
        return copy.deepcopy(usuario) if usuario else None
