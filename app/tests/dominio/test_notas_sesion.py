from types import SimpleNamespace

import pytest
from dominio.controlador_lectura import ControladorLectura
from dominio.models_nota import MAX_CARACTERES_NOTA
from dominio.servicio_notas_sesion import ServicioNotasSesion
from persistencia.memoria.libros import RepositorioLibrosMemoria
from persistencia.memoria.notas import RepositorioNotasMemoria
from persistencia.memoria.sesiones import RepositorioSesionesMemoria


@pytest.fixture
def app():
    libros = RepositorioLibrosMemoria()
    sesiones = RepositorioSesionesMemoria(repo_libros=libros)
    ctrl = ControladorLectura(libros, sesiones)
    libro = ctrl.registrar_libro("u1", "Quijote", "Cervantes", "Novela", 200)
    sesion = ctrl.iniciar_sesion_lectura(libro.id_libro, "u1", 0)
    return SimpleNamespace(
        ctrl=ctrl,
        libro=libro,
        sesion=sesion,
        servicio=ServicioNotasSesion(RepositorioNotasMemoria(sesiones)),
    )


@pytest.fixture
def guardada(app):
    app.ctrl.finalizar_y_guardar_sesion(app.sesion, 20)
    return app


def textos(app):
    return [n.texto for n in app.servicio.obtener_notas(app.libro.id_libro)]


def test_agrega_la_nota_sin_los_espacios_sobrantes(guardada):
    nota = guardada.servicio.agregar_nota(guardada.sesion, "  Una idea \n")

    assert (nota.sesion_id, nota.usuario_id) == (guardada.sesion.id_sesion, "u1")
    assert textos(guardada) == ["Una idea"]


def test_rechaza_una_sesion_sin_guardar(app):
    with pytest.raises(ValueError, match="guardada"):
        app.servicio.agregar_nota(app.sesion, "Idea")
    assert textos(app) == []


def test_acepta_el_maximo_exacto(guardada):
    justo = "a" * MAX_CARACTERES_NOTA
    guardada.servicio.agregar_nota(guardada.sesion, justo)
    assert textos(guardada) == [justo]


@pytest.mark.parametrize("texto", ["", "   ", "a" * (MAX_CARACTERES_NOTA + 1)])
def test_rechaza_un_texto_no_valido_al_agregar(guardada, texto):
    with pytest.raises(ValueError):
        guardada.servicio.agregar_nota(guardada.sesion, texto)
    assert textos(guardada) == []


def test_rechaza_una_segunda_nota(guardada):
    guardada.servicio.agregar_nota(guardada.sesion, "uno")
    with pytest.raises(ValueError, match="ya tiene"):
        guardada.servicio.agregar_nota(guardada.sesion, "dos")
    assert textos(guardada) == ["uno"]


def test_edita_la_nota(guardada):
    nota = guardada.servicio.agregar_nota(guardada.sesion, "antes")

    assert guardada.servicio.editar_nota(nota, "  después ") is True
    assert nota.texto == "después"
    assert textos(guardada) == ["después"]


def test_editar_con_texto_no_valido_no_cambia_nada(guardada):
    nota = guardada.servicio.agregar_nota(guardada.sesion, "antes")

    with pytest.raises(ValueError):
        guardada.servicio.editar_nota(nota, "  ")

    assert nota.texto == "antes"
    assert textos(guardada) == ["antes"]


def test_borrar_y_luego_editar_devuelve_false(guardada):
    nota = guardada.servicio.agregar_nota(guardada.sesion, "antes")

    assert guardada.servicio.borrar_nota(nota.id_nota) is True
    assert guardada.servicio.editar_nota(nota, "después") is False
    assert nota.texto == "antes"
    assert textos(guardada) == []


def test_descartar_la_sesion_oculta_su_nota(guardada):
    guardada.servicio.agregar_nota(guardada.sesion, "Idea")

    guardada.ctrl.descartar_sesion(guardada.sesion.id_sesion)

    assert textos(guardada) == []


@pytest.mark.parametrize("texto", ["", "  \n ", None])
def test_sin_texto_no_hay_nota_ni_aviso(guardada, texto):
    guardada.servicio.validar_nota_opcional(texto)
    assert guardada.servicio.agregar_nota_opcional(guardada.sesion, texto) == ""
    assert textos(guardada) == []


def test_valida_la_nota_antes_de_tener_sesion_guardada(app):
    app.servicio.validar_nota_opcional("Idea")
    with pytest.raises(ValueError, match="2000"):
        app.servicio.validar_nota_opcional("a" * (MAX_CARACTERES_NOTA + 1))


def test_la_nota_opcional_se_guarda_y_lo_avisa(guardada):
    aviso = guardada.servicio.agregar_nota_opcional(guardada.sesion, "Idea")

    assert aviso == " Nota guardada."
    assert textos(guardada) == ["Idea"]


def test_si_la_base_falla_lo_avisa_sin_lanzar_error(guardada):
    def fallar(nota):
        raise OSError("disco lleno")

    guardada.servicio.repo_notas.guardar_nota = fallar

    aviso = guardada.servicio.agregar_nota_opcional(guardada.sesion, "Idea")

    assert aviso == " La nota no se pudo guardar."
    assert (
        len(guardada.ctrl.repo_sesiones.obtener_sesiones(guardada.libro.id_libro)) == 1
    )


def test_las_notas_salen_ordenadas_por_fecha_de_sesion(guardada):
    primera = guardada.sesion
    segunda = guardada.ctrl.iniciar_sesion_lectura(guardada.libro.id_libro, "u1", 20)
    guardada.ctrl.finalizar_y_guardar_sesion(segunda, 40)
    # se anota primero la sesión más reciente
    guardada.servicio.agregar_nota(segunda, "reciente")
    guardada.servicio.agregar_nota(primera, "antigua")

    pares = guardada.servicio.obtener_notas_con_sesion(
        guardada.libro.id_libro, [segunda, primera]
    )

    assert [(n.texto, s.pagina_fin) for n, s in pares] == [
        ("antigua", 20),
        ("reciente", 40),
    ]


def test_sabe_si_una_sesion_tiene_nota(guardada):
    assert guardada.servicio.tiene_nota(guardada.sesion) is False
    nota = guardada.servicio.agregar_nota(guardada.sesion, "Idea")
    assert guardada.servicio.tiene_nota(guardada.sesion) is True
    guardada.servicio.borrar_nota(nota.id_nota)
    assert guardada.servicio.tiene_nota(guardada.sesion) is False
