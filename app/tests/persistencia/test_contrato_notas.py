import pytest
from dominio.models_libro import Libro
from dominio.models_nota import NotaSesion
from dominio.models_sesion import SesionLectura


@pytest.fixture
def con_sesiones(lectores):
    """l1 (sesiones s1 y s2) y l2 (sesión s3), en memoria y en SQLite."""
    for id_libro in ("l1", "l2"):
        lectores.libros.guardar_libro(
            Libro(
                usuario_id="u1",
                titulo="T",
                autor="A",
                genero="",
                total_paginas=100,
                id_libro=id_libro,
            )
        )
    for id_sesion, libro_id in (("s1", "l1"), ("s2", "l1"), ("s3", "l2")):
        lectores.sesiones.registrar_sesion(
            SesionLectura(
                libro_id=libro_id,
                usuario_id="u1",
                pagina_inicio=0,
                id_sesion=id_sesion,
            )
        )
    return lectores.libros, lectores.sesiones, lectores.notas


def nota(sesion_id="s1", texto="Idea"):
    return NotaSesion(sesion_id=sesion_id, usuario_id="u1", texto=texto)


def textos(notas, libro_id="l1"):
    return [n.texto for n in notas.obtener_notas(libro_id)]


def test_guardar_y_recuperar_conserva_los_datos(con_sesiones):
    _, _, notas = con_sesiones
    original = nota()
    assert notas.guardar_nota(original) is True

    (leida,) = notas.obtener_notas("l1")
    assert (leida.id_nota, leida.sesion_id, leida.usuario_id, leida.texto) == (
        original.id_nota,
        "s1",
        "u1",
        "Idea",
    )


def test_solo_las_notas_del_libro_pedido_en_orden_de_creacion(con_sesiones):
    _, _, notas = con_sesiones
    primera = nota("s2", "primera")
    for n in (primera, nota("s1", "segunda"), nota("s3", "otro libro")):
        notas.guardar_nota(n)
    primera.cambiar_texto("primera editada")
    notas.guardar_nota(primera)  # editar no cambia el orden

    assert textos(notas) == ["primera editada", "segunda"]
    assert textos(notas, "l2") == ["otro libro"]
    assert textos(notas, "no-existe") == []


def test_una_sola_nota_activa_por_sesion(con_sesiones):
    _, _, notas = con_sesiones
    notas.guardar_nota(nota(texto="uno"))
    assert notas.guardar_nota(nota(texto="dos")) is False
    assert textos(notas) == ["uno"]


def test_lo_guardado_y_lo_devuelto_son_copias(con_sesiones):
    _, _, notas = con_sesiones
    original = nota(texto="guardado")
    notas.guardar_nota(original)

    original.cambiar_texto("sin guardar")
    notas.obtener_notas("l1")[0].cambiar_texto("sin guardar")

    assert textos(notas) == ["guardado"]


def test_borrar_es_logico_y_no_se_revive(con_sesiones):
    _, _, notas = con_sesiones
    n = nota()
    notas.guardar_nota(n)

    assert notas.borrar_nota(n.id_nota) is True
    assert textos(notas) == []
    assert notas.borrar_nota(n.id_nota) is False
    assert notas.borrar_nota("no-existe") is False
    assert notas.guardar_nota(n) is False
    assert textos(notas) == []


def test_tras_borrar_la_sesion_admite_una_nota_nueva(con_sesiones):
    _, _, notas = con_sesiones
    vieja = nota(texto="vieja")
    notas.guardar_nota(vieja)
    notas.borrar_nota(vieja.id_nota)

    assert notas.guardar_nota(nota(texto="nueva")) is True
    assert textos(notas) == ["nueva"]


def test_oculta_la_nota_de_una_sesion_descartada(con_sesiones):
    _, sesiones, notas = con_sesiones
    notas.guardar_nota(nota("s1", "se oculta"))
    notas.guardar_nota(nota("s2", "se ve"))

    sesiones.borrar_sesion("s1")

    assert textos(notas) == ["se ve"]


def test_oculta_las_notas_de_un_libro_borrado(con_sesiones):
    libros, _, notas = con_sesiones
    notas.guardar_nota(nota())

    libros.borrar_libro("l1")

    assert textos(notas) == []
