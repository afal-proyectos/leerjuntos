import pytest
from dominio.controlador_lectura import ControladorLectura
from persistencia.memoria.libros import RepositorioLibrosMemoria
from persistencia.memoria.sesiones import RepositorioSesionesMemoria
from dominio.models_sesion import EstadoSesion


def crear_controlador():
    repo_libros = RepositorioLibrosMemoria()
    return ControladorLectura(
        repo_libros, RepositorioSesionesMemoria(repo_libros=repo_libros)
    )


def leer(ctrl, libro, pagina_inicio, pagina_fin):
    """Registra una sesión de lectura completa de pagina_inicio a pagina_fin."""
    sesion = ctrl.iniciar_sesion_lectura(
        libro.id_libro, libro.usuario_id, pagina_inicio
    )
    ctrl.finalizar_y_guardar_sesion(sesion, pagina_fin)
    return sesion


def test_editar_libro_actualiza_los_datos():
    ctrl = crear_controlador()
    libro = ctrl.registrar_libro("u1", "Quijote", "Cervantes", "Novela", 200)

    libro.titulo = "Don Quijote"
    assert ctrl.editar_libro(libro) is True
    assert ctrl.obtener_biblioteca("u1")[0].titulo == "Don Quijote"


def test_editar_rechaza_total_menor_a_la_pagina_mas_avanzada_leida():
    ctrl = crear_controlador()
    libro = ctrl.registrar_libro("u1", "Quijote", "Cervantes", "Novela", 200)
    leer(ctrl, libro, 0, 50)

    libro.total_paginas = 49
    with pytest.raises(ValueError, match="50"):
        ctrl.editar_libro(libro)
    assert ctrl.obtener_biblioteca("u1")[0].total_paginas == 200  # no cambió

    libro.total_paginas = 50  # justo en la página más avanzada: se permite
    assert ctrl.editar_libro(libro) is True


def test_editar_ignora_sesiones_descartadas_al_validar_el_total():
    ctrl = crear_controlador()
    libro = ctrl.registrar_libro("u1", "Quijote", "Cervantes", "Novela", 200)
    sesion = leer(ctrl, libro, 0, 150)
    ctrl.descartar_sesion(sesion.id_sesion)

    libro.total_paginas = 100
    assert ctrl.editar_libro(libro) is True


def test_borrar_libro_lo_quita_de_la_biblioteca():
    ctrl = crear_controlador()
    libro = ctrl.registrar_libro("u1", "Quijote", "Cervantes", "Novela", 200)

    assert ctrl.borrar_libro(libro.id_libro) is True
    assert ctrl.obtener_biblioteca("u1") == []
    assert ctrl.borrar_libro(libro.id_libro) is False


def test_no_se_guarda_una_sesion_de_un_libro_borrado():
    ctrl = crear_controlador()
    libro = ctrl.registrar_libro("u1", "Quijote", "Cervantes", "Novela", 200)
    sesion = ctrl.iniciar_sesion_lectura(libro.id_libro, "u1", 0)
    ctrl.borrar_libro(libro.id_libro)

    with pytest.raises(ValueError, match="biblioteca"):
        ctrl.finalizar_y_guardar_sesion(sesion, 10)
    assert ctrl.repo_sesiones.obtener_sesiones(libro.id_libro) == []


def test_descartar_sesion_la_quita_de_las_consultas():
    ctrl = crear_controlador()
    libro = ctrl.registrar_libro("u1", "Quijote", "Cervantes", "Novela", 200)
    sesion = leer(ctrl, libro, 0, 20)

    assert ctrl.descartar_sesion(sesion.id_sesion) is True
    assert ctrl.repo_sesiones.obtener_sesiones(libro.id_libro) == []
    assert ctrl.descartar_sesion(sesion.id_sesion) is False


def test_las_sesiones_de_un_libro_borrado_dejan_de_verse():
    ctrl = crear_controlador()
    libro = ctrl.registrar_libro("u1", "Quijote", "Cervantes", "Novela", 200)
    leer(ctrl, libro, 0, 20)
    assert len(ctrl.repo_sesiones.obtener_sesiones_por_usuario("u1")) == 1

    ctrl.borrar_libro(libro.id_libro)

    assert ctrl.repo_sesiones.obtener_sesiones(libro.id_libro) == []
    assert ctrl.repo_sesiones.obtener_sesiones_por_usuario("u1") == []


def test_finalizar_rechaza_pagina_final_mayor_al_total():
    ctrl = crear_controlador()
    libro = ctrl.registrar_libro("u1", "Quijote", "Cervantes", "Novela", 200)
    sesion = ctrl.iniciar_sesion_lectura(libro.id_libro, "u1", 0)

    with pytest.raises(ValueError, match="200"):
        ctrl.finalizar_y_guardar_sesion(sesion, 201)

    assert sesion.estado == EstadoSesion.LEYENDO  # la sesión no se tocó
    assert ctrl.repo_sesiones.obtener_sesiones(libro.id_libro) == []


def test_finalizar_rechaza_pagina_inicial_mayor_al_total():
    ctrl = crear_controlador()
    libro = ctrl.registrar_libro("u1", "Quijote", "Cervantes", "Novela", 200)
    sesion = ctrl.iniciar_sesion_lectura(libro.id_libro, "u1", 250)

    with pytest.raises(ValueError, match="inicial"):
        ctrl.finalizar_y_guardar_sesion(sesion, 260)

    assert ctrl.repo_sesiones.obtener_sesiones(libro.id_libro) == []


def test_finalizar_acepta_la_pagina_final_igual_al_total():
    ctrl = crear_controlador()
    libro = ctrl.registrar_libro("u1", "Quijote", "Cervantes", "Novela", 200)
    sesion = ctrl.iniciar_sesion_lectura(libro.id_libro, "u1", 150)

    ctrl.finalizar_y_guardar_sesion(sesion, 200)

    assert len(ctrl.repo_sesiones.obtener_sesiones(libro.id_libro)) == 1


def test_editar_libro_borrado_devuelve_false():
    ctrl = crear_controlador()
    libro = ctrl.registrar_libro("u1", "Quijote", "Cervantes", "Novela", 200)
    ctrl.borrar_libro(libro.id_libro)

    libro.titulo = "Don Quijote"
    assert ctrl.editar_libro(libro) is False


def test_registrar_libro_guarda_la_portada_y_sin_ella_queda_vacia():
    ctrl = crear_controlador()
    con = ctrl.registrar_libro(
        "u1", "Quijote", "Cervantes", "Novela", 200, portada_url="https://c/q.jpg"
    )
    sin = ctrl.registrar_libro("u1", "Otro", "Autor", "Novela", 100)

    assert (
        ctrl.repo_libros.obtener_libro_por_id(con.id_libro).portada_url
        == "https://c/q.jpg"
    )
    assert ctrl.repo_libros.obtener_libro_por_id(sin.id_libro).portada_url == ""


def test_registrar_libro_rechaza_una_portada_que_no_es_https():
    ctrl = crear_controlador()
    with pytest.raises(ValueError, match="https"):
        ctrl.registrar_libro(
            "u1", "Quijote", "Cervantes", "Novela", 200, portada_url="http://c/q.jpg"
        )
    assert ctrl.obtener_biblioteca("u1") == []


def test_editar_libro_rechaza_portada_no_https_y_acepta_vaciarla():
    ctrl = crear_controlador()
    libro = ctrl.registrar_libro(
        "u1", "Quijote", "Cervantes", "Novela", 200, portada_url="https://c/q.jpg"
    )

    libro.portada_url = "http://c/q.jpg"
    with pytest.raises(ValueError, match="https"):
        ctrl.editar_libro(libro)

    libro.portada_url = ""
    assert ctrl.editar_libro(libro) is True
    assert ctrl.obtener_biblioteca("u1")[0].portada_url == ""
