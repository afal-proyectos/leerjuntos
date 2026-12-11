from datetime import UTC, datetime, timedelta

import pytest
from dominio.models_usuario import Usuario
from dominio.seguridad import encriptar_contrasena
from dominio.servicio_autenticacion import ServicioAutenticacion
from persistencia.sqlite.conexion import aplicar_migraciones, transaccion
from persistencia.sqlite.usuarios import RepositorioUsuariosSQLite


class RelojFalso:
    """Avanza un minuto en cada lectura: updated_at siempre cambia entre operaciones."""

    def __init__(self):
        self._t = datetime(2026, 1, 1, tzinfo=UTC)

    def __call__(self):
        self._t += timedelta(minutes=1)
        return self._t


@pytest.fixture
def db(tmp_path):
    ruta = str(tmp_path / "usuarios.db")
    aplicar_migraciones(ruta)
    return ruta


@pytest.fixture
def repo(db):
    return RepositorioUsuariosSQLite(db, reloj=RelojFalso())


def usuario(apodo="Ana", email="ana@correo.com"):
    return Usuario(email=email, apodo=apodo, clave_hash="hash-de-prueba")


def fila(db, sql, params=()):
    with transaccion(db) as conn:
        return conn.execute(sql, params).fetchone()


def test_guardar_y_buscar_por_apodo_sin_distinguir_mayusculas_y_por_id(repo):
    original = usuario("Ana")
    assert repo.guardar_usuario(original) is True

    for apodo in ("Ana", "ANA", "ana"):
        assert repo.obtener_usuario_por_apodo(apodo).to_dict() == original.to_dict()
    assert (
        repo.obtener_usuario_por_id(original.id_usuario).to_dict() == original.to_dict()
    )


@pytest.mark.parametrize("primero, segundo", [("Ana", "ANA"), ("Ñandú", "ñandú")])
def test_apodo_repetido_falla_de_forma_controlada(repo, primero, segundo):
    original = usuario(primero, "uno@correo.com")
    repo.guardar_usuario(original)

    assert repo.guardar_usuario(usuario(segundo, "dos@correo.com")) is False

    assert repo.obtener_usuario_por_apodo(primero).id_usuario == original.id_usuario


def test_guardar_existente_actualiza_y_puede_conservar_su_propio_apodo(repo, db):
    u = usuario("Ana")
    repo.guardar_usuario(u)
    antes = fila(
        db, "SELECT updated_at FROM usuarios WHERE id_usuario = ?", (u.id_usuario,)
    )[0]

    u.email = "nuevo@correo.com"
    u.apodo = "ANA"  # solo cambia la capitalización de su propio apodo
    assert repo.guardar_usuario(u) is True

    despues = fila(
        db, "SELECT updated_at FROM usuarios WHERE id_usuario = ?", (u.id_usuario,)
    )[0]
    leido = repo.obtener_usuario_por_id(u.id_usuario)
    assert despues != antes
    assert (leido.email, leido.apodo) == ("nuevo@correo.com", "ANA")


def test_buscar_inexistente_devuelve_none_sin_errores(repo):
    assert repo.obtener_usuario_por_apodo("nadie") is None
    assert repo.obtener_usuario_por_id("no-existe") is None


def test_la_contrasena_se_guarda_solo_como_hash(repo, db):
    servicio = ServicioAutenticacion(repo_usuarios=repo)
    exito, _, _ = servicio.registrar_usuario("lucas@correo.com", "Lucas", "clave123")
    assert exito is True

    registro = fila(db, "SELECT * FROM usuarios WHERE apodo = 'Lucas'")
    assert "clave123" not in " ".join(str(campo) for campo in registro)
    assert fila(db, "SELECT clave_hash FROM usuarios WHERE apodo = 'Lucas'")[
        0
    ] == encriptar_contrasena("clave123")


def test_el_servicio_informa_el_apodo_repetido_con_su_mensaje(repo):
    servicio = ServicioAutenticacion(repo_usuarios=repo)
    servicio.registrar_usuario("uno@correo.com", "Carlos", "12345")

    exito, mensaje, usuario_nuevo = servicio.registrar_usuario(
        "dos@correo.com", "carlos", "54321"
    )

    assert exito is False
    assert usuario_nuevo is None
    assert "ya está registrado" in mensaje


def test_se_puede_iniciar_sesion_con_un_usuario_guardado_en_sqlite(repo):
    servicio = ServicioAutenticacion(repo_usuarios=repo)
    servicio.registrar_usuario("lucas@correo.com", "Lucas", "clave123")

    exito, _, encontrado = servicio.iniciar_sesion("LUCAS", "clave123")
    assert exito is True and encontrado.apodo == "Lucas"
    assert servicio.iniciar_sesion("Lucas", "mala")[0] is False
