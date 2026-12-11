import pytest

from dominio.servicio_autenticacion import ServicioAutenticacion
from persistencia.memoria.usuarios import RepositorioUsuariosMemoria


def test_registro_usuario_valido():
    """Verifica un registro exitoso de usuario con datos correctos."""
    repo = RepositorioUsuariosMemoria()
    servicio = ServicioAutenticacion(repo_usuarios=repo)

    exito, msg, usuario = servicio.registrar_usuario("test@correo.com", "Ana", "12345")
    assert exito is True
    assert usuario is not None
    assert usuario.apodo == "Ana"
    assert repo.obtener_usuario_por_apodo("Ana") is not None


def test_registro_apodo_repetido():
    """Verifica que no se puede registrar un usuario con un apodo ya existente (case insensitive)."""
    repo = RepositorioUsuariosMemoria()
    servicio = ServicioAutenticacion(repo_usuarios=repo)

    servicio.registrar_usuario("ana1@correo.com", "Carlos", "12345")
    exito, msg, usuario = servicio.registrar_usuario(
        "ana2@correo.com", "carlos", "54321"
    )

    assert exito is False
    assert usuario is None
    assert "ya está registrado" in msg


def test_registro_contrasena_fuera_de_rango():
    """Verifica restricciones de longitud de contraseña (debe ser de 4 a 8 caracteres)."""
    repo = RepositorioUsuariosMemoria()
    servicio = ServicioAutenticacion(repo_usuarios=repo)

    # Contraseña muy corta (< 4)
    exito, _, _ = servicio.registrar_usuario("test@correo.com", "User1", "123")
    assert exito is False

    # Contraseña muy larga (> 8)
    exito, _, _ = servicio.registrar_usuario("test@correo.com", "User1", "123456789")
    assert exito is False


def test_registro_correo_invalido():
    """Verifica que se rechacen correos sin '@' o '.'."""
    repo = RepositorioUsuariosMemoria()
    servicio = ServicioAutenticacion(repo_usuarios=repo)

    exito, _, _ = servicio.registrar_usuario("correosinformato", "User1", "12345")
    assert exito is False


def test_iniciar_sesion_exitoso_y_clave_incorrecta():
    """Verifica inicio de sesión exitoso y rechazo por clave incorrecta."""
    repo = RepositorioUsuariosMemoria()
    servicio = ServicioAutenticacion(repo_usuarios=repo)

    servicio.registrar_usuario("lucas@correo.com", "Lucas", "clave123")

    # Clave incorrecta
    exito, msg, usuario = servicio.iniciar_sesion("Lucas", "clave_mala")
    assert exito is False
    assert usuario is None

    # Clave correcta
    exito, msg, usuario = servicio.iniciar_sesion("Lucas", "clave123")
    assert exito is True
    assert usuario is not None
    assert usuario.apodo == "Lucas"


class RepoQueRechazaApodos(RepositorioUsuariosMemoria):
    """Simula una carrera: la búsqueda previa no ve al usuario, pero guardar lo rechaza."""

    def obtener_usuario_por_apodo(self, apodo):
        return None


def test_registro_informa_cuando_el_repositorio_rechaza_el_apodo():
    servicio = ServicioAutenticacion(repo_usuarios=RepoQueRechazaApodos())
    servicio.registrar_usuario("a@correo.com", "Ana", "12345")

    exito, mensaje, usuario = servicio.registrar_usuario("b@correo.com", "ANA", "12345")

    assert exito is False
    assert usuario is None
    assert "ya está registrado" in mensaje
