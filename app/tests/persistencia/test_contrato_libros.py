import pytest
from dominio.models_libro import Libro
from dominio.models_sesion import EstadoSesion, SesionLectura


def libro(usuario_id="u1", titulo="Quijote", total=200, **extra):
    return Libro(
        usuario_id=usuario_id,
        titulo=titulo,
        autor="Cervantes",
        genero="Novela",
        total_paginas=total,
        **extra,
    )


def test_guardar_y_obtener_por_id_devuelve_los_mismos_datos(lectores):
    original = libro(portada_url="http://portada/q.jpg")
    assert lectores.libros.guardar_libro(original) is True

    leido = lectores.libros.obtener_libro_por_id(original.id_libro)
    assert leido is not None
    assert leido.to_dict() == original.to_dict()


def test_guardar_existente_actualiza_sin_duplicar(lectores):
    original = libro()
    lectores.libros.guardar_libro(original)

    original.titulo = "Don Quijote"
    lectores.libros.guardar_libro(original)

    assert (
        lectores.libros.obtener_libro_por_id(original.id_libro).titulo == "Don Quijote"
    )
    assert len(lectores.libros.obtener_libros("u1")) == 1


def test_lo_devuelto_es_una_copia(lectores):
    original = libro()
    lectores.libros.guardar_libro(original)

    leido = lectores.libros.obtener_libro_por_id(original.id_libro)
    leido.titulo = "Cambiado sin guardar"

    assert lectores.libros.obtener_libro_por_id(original.id_libro).titulo == "Quijote"


def test_editar_cambia_los_campos_editables_y_no_al_dueno(lectores):
    original = libro()
    lectores.libros.guardar_libro(original)

    original.titulo, original.autor, original.genero = "Nuevo", "Otro", "Ensayo"
    original.total_paginas, original.portada_url = 300, "http://nueva.jpg"
    original.usuario_id = "u2"  # el dueño no se puede cambiar editando
    assert lectores.libros.editar_libro(original) is True

    leido = lectores.libros.obtener_libro_por_id(original.id_libro)
    assert (leido.titulo, leido.autor, leido.genero) == ("Nuevo", "Otro", "Ensayo")
    assert (leido.total_paginas, leido.portada_url) == (300, "http://nueva.jpg")
    assert leido.usuario_id == "u1"


def test_editar_no_pierde_las_sesiones_del_libro(lectores):
    original = libro()
    lectores.libros.guardar_libro(original)
    s = SesionLectura(libro_id=original.id_libro, usuario_id="u1", pagina_inicio=0)
    s.pagina_fin, s.estado = 10, EstadoSesion.GUARDADA
    lectores.sesiones.registrar_sesion(s)

    original.titulo = "Nuevo"
    lectores.libros.editar_libro(original)

    assert [
        x.id_sesion for x in lectores.sesiones.obtener_sesiones(original.id_libro)
    ] == [s.id_sesion]


def test_editar_libro_inexistente_o_borrado_devuelve_false(lectores):
    assert lectores.libros.editar_libro(libro()) is False
    borrado = libro()
    lectores.libros.guardar_libro(borrado)
    lectores.libros.borrar_libro(borrado.id_libro)
    assert lectores.libros.editar_libro(borrado) is False


def test_borrar_oculta_el_libro_de_las_consultas(lectores):
    l = libro()
    lectores.libros.guardar_libro(l)

    assert lectores.libros.borrar_libro(l.id_libro) is True

    assert lectores.libros.obtener_libro_por_id(l.id_libro) is None
    assert lectores.libros.obtener_libros("u1") == []
    assert lectores.libros.borrar_libro(l.id_libro) is False  # ya estaba borrado
    assert lectores.libros.borrar_libro("no-existe") is False


def test_guardar_un_libro_borrado_no_lo_revive(lectores):
    l = libro()
    lectores.libros.guardar_libro(l)
    lectores.libros.borrar_libro(l.id_libro)

    lectores.libros.guardar_libro(l)

    assert lectores.libros.obtener_libro_por_id(l.id_libro) is None


def test_obtener_libros_solo_del_usuario_y_no_borrados_en_orden_de_creacion(lectores):
    a1, a2, a3, b1 = (
        libro("u1", "A1"),
        libro("u1", "A2"),
        libro("u1", "A3"),
        libro("u2", "B1"),
    )
    for l in (a1, a2, a3, b1):
        lectores.libros.guardar_libro(l)
    lectores.libros.borrar_libro(a2.id_libro)

    assert [l.titulo for l in lectores.libros.obtener_libros("u1")] == ["A1", "A3"]
    assert [l.titulo for l in lectores.libros.obtener_libros("u2")] == ["B1"]
    assert lectores.libros.obtener_libros("nadie") == []


def test_obtener_libro_por_id_inexistente_devuelve_none(lectores):
    assert lectores.libros.obtener_libro_por_id("no-existe") is None
