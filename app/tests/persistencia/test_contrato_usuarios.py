import pytest
from dominio.models_usuario import Usuario
from dominio.servicio_autenticacion import ServicioAutenticacion


def usuario(apodo="Ana", email="ana@correo.com"):
    return Usuario(email=email, apodo=apodo, clave_hash="hash-de-prueba")


def test_guardar_y_buscar_por_apodo_sin_distinguir_mayusculas_y_por_id(repos):
    original = usuario("Ana")
    assert repos.usuarios.guardar_usuario(original) is True

    for apodo in ("Ana", "ANA", "ana"):
        assert (
            repos.usuarios.obtener_usuario_por_apodo(apodo).to_dict()
            == original.to_dict()
        )
    assert (
        repos.usuarios.obtener_usuario_por_id(original.id_usuario).to_dict()
        == original.to_dict()
    )


@pytest.mark.parametrize("primero, segundo", [("Ana", "ANA"), ("Ñandú", "ñandú")])
def test_apodo_repetido_falla_de_forma_controlada(repos, primero, segundo):
    original = usuario(primero, "uno@correo.com")
    repos.usuarios.guardar_usuario(original)

    assert repos.usuarios.guardar_usuario(usuario(segundo, "dos@correo.com")) is False

    assert (
        repos.usuarios.obtener_usuario_por_apodo(primero).id_usuario
        == original.id_usuario
    )


def test_la_tilde_distingue_apodos(repos):
    assert repos.usuarios.guardar_usuario(usuario("Jose", "uno@correo.com")) is True
    assert repos.usuarios.guardar_usuario(usuario("José", "dos@correo.com")) is True


def test_guardar_existente_actualiza_y_puede_conservar_su_propio_apodo(repos):
    u = usuario("Ana")
    repos.usuarios.guardar_usuario(u)

    u.email = "nuevo@correo.com"
    u.apodo = "ANA"  # solo cambia la capitalización de su propio apodo
    assert repos.usuarios.guardar_usuario(u) is True

    leido = repos.usuarios.obtener_usuario_por_id(u.id_usuario)
    assert (leido.email, leido.apodo) == ("nuevo@correo.com", "ANA")


def test_buscar_inexistente_devuelve_none_sin_errores(repos):
    assert repos.usuarios.obtener_usuario_por_apodo("nadie") is None
    assert repos.usuarios.obtener_usuario_por_id("no-existe") is None


def test_lo_devuelto_es_una_copia(repos):
    original = usuario()
    repos.usuarios.guardar_usuario(original)

    leido = repos.usuarios.obtener_usuario_por_id(original.id_usuario)
    leido.email = "cambiado@sin.guardar"

    assert (
        repos.usuarios.obtener_usuario_por_id(original.id_usuario).email
        == "ana@correo.com"
    )


def test_el_servicio_informa_el_apodo_repetido_con_su_mensaje(repos):
    servicio = ServicioAutenticacion(repo_usuarios=repos.usuarios)
    servicio.registrar_usuario("uno@correo.com", "Carlos", "12345")

    exito, mensaje, usuario_nuevo = servicio.registrar_usuario(
        "dos@correo.com", "carlos", "54321"
    )

    assert exito is False
    assert usuario_nuevo is None
    assert "ya está registrado" in mensaje


def test_se_puede_iniciar_sesion_con_un_usuario_guardado(repos):
    servicio = ServicioAutenticacion(repo_usuarios=repos.usuarios)
    servicio.registrar_usuario("lucas@correo.com", "Lucas", "clave123")

    exito, _, encontrado = servicio.iniciar_sesion("LUCAS", "clave123")
    assert exito is True and encontrado.apodo == "Lucas"
    assert servicio.iniciar_sesion("Lucas", "mala")[0] is False
