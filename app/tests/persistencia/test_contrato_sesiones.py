from datetime import UTC, datetime, timedelta

import pytest
from dominio.models_libro import Libro
from dominio.models_sesion import EstadoSesion, SesionLectura


@pytest.fixture
def con_libros(lectores):
    """l1 y l2 son de u1; l3 es de u2."""
    for id_libro, usuario_id in (("l1", "u1"), ("l2", "u1"), ("l3", "u2")):
        lectores.libros.guardar_libro(
            Libro(
                usuario_id=usuario_id,
                titulo="T",
                autor="A",
                genero="Novela",
                total_paginas=500,
                id_libro=id_libro,
            )
        )
    return lectores


def sesion(
    libro_id="l1", usuario_id="u1", inicio=0, fin=20, estado=EstadoSesion.GUARDADA
):
    s = SesionLectura(libro_id=libro_id, usuario_id=usuario_id, pagina_inicio=inicio)
    s.inicio_utc = datetime(2026, 3, 5, 10, 0, tzinfo=UTC)
    s.fin_utc = s.inicio_utc + timedelta(minutes=30)
    s.pagina_fin = fin
    s.minutos_pausa = 2.5
    s.estado = estado
    return s


def test_registrar_y_recuperar_conserva_todos_los_datos(con_libros):
    original = sesion()
    assert con_libros.sesiones.registrar_sesion(original) is True

    (leida,) = con_libros.sesiones.obtener_sesiones("l1")
    assert leida.id_sesion == original.id_sesion
    assert (leida.libro_id, leida.usuario_id) == ("l1", "u1")
    assert (leida.pagina_inicio, leida.pagina_fin) == (0, 20)
    assert leida.minutos_pausa == 2.5
    assert leida.estado == EstadoSesion.GUARDADA
    assert leida.inicio_utc == original.inicio_utc
    assert leida.fin_utc == original.fin_utc


def test_las_fechas_recuperadas_son_datetime_con_zona_utc(con_libros):
    con_libros.sesiones.registrar_sesion(sesion())
    (leida,) = con_libros.sesiones.obtener_sesiones("l1")
    for fecha in (leida.inicio_utc, leida.fin_utc):
        assert isinstance(fecha, datetime)
        assert fecha.utcoffset() == timedelta(0)


def test_sesion_sin_fin_conserva_los_nulos(con_libros):
    s = SesionLectura(libro_id="l1", usuario_id="u1", pagina_inicio=5)
    con_libros.sesiones.registrar_sesion(s)
    (leida,) = con_libros.sesiones.obtener_sesiones("l1")
    assert (leida.pagina_fin, leida.inicio_utc, leida.fin_utc) == (None, None, None)
    assert leida.estado == EstadoSesion.INACTIVA


def test_registrar_existente_reemplaza_sin_duplicar(con_libros):
    s = sesion(estado=EstadoSesion.FINALIZADA)
    con_libros.sesiones.registrar_sesion(s)

    s.estado = EstadoSesion.GUARDADA
    con_libros.sesiones.registrar_sesion(s)

    sesiones = con_libros.sesiones.obtener_sesiones("l1")
    assert len(sesiones) == 1 and sesiones[0].estado == EstadoSesion.GUARDADA


def test_lo_devuelto_es_una_copia(con_libros):
    con_libros.sesiones.registrar_sesion(sesion())
    (leida,) = con_libros.sesiones.obtener_sesiones("l1")
    leida.pagina_fin = 999

    assert con_libros.sesiones.obtener_sesiones("l1")[0].pagina_fin == 20


def test_obtener_sesiones_solo_del_libro_y_no_borradas(con_libros):
    a, b, otro = sesion("l1"), sesion("l1", inicio=20, fin=40), sesion("l2")
    for s in (a, b, otro):
        con_libros.sesiones.registrar_sesion(s)
    con_libros.sesiones.borrar_sesion(b.id_sesion)

    assert [s.id_sesion for s in con_libros.sesiones.obtener_sesiones("l1")] == [
        a.id_sesion
    ]
    assert [s.id_sesion for s in con_libros.sesiones.obtener_sesiones("l2")] == [
        otro.id_sesion
    ]
    assert con_libros.sesiones.obtener_sesiones("no-existe") == []


def test_obtener_por_usuario_junta_todos_sus_libros(con_libros):
    s1, s2, ajena = sesion("l1"), sesion("l2"), sesion("l3", usuario_id="u2")
    for s in (s1, s2, ajena):
        con_libros.sesiones.registrar_sesion(s)

    ids = {s.id_sesion for s in con_libros.sesiones.obtener_sesiones_por_usuario("u1")}
    assert ids == {s1.id_sesion, s2.id_sesion}
    assert con_libros.sesiones.obtener_sesiones_por_usuario("nadie") == []


def test_borrar_deja_de_contar_la_sesion(con_libros):
    s = sesion()
    con_libros.sesiones.registrar_sesion(s)

    assert con_libros.sesiones.borrar_sesion(s.id_sesion) is True

    assert con_libros.sesiones.obtener_sesiones("l1") == []
    assert con_libros.sesiones.obtener_sesiones_por_usuario("u1") == []
    assert con_libros.sesiones.borrar_sesion(s.id_sesion) is False  # ya estaba borrada
    assert con_libros.sesiones.borrar_sesion("no-existe") is False


def test_las_sesiones_de_un_libro_borrado_dejan_de_verse(con_libros):
    en_borrado, en_activo = sesion("l1"), sesion("l2")
    con_libros.sesiones.registrar_sesion(en_borrado)
    con_libros.sesiones.registrar_sesion(en_activo)

    con_libros.libros.borrar_libro("l1")

    assert con_libros.sesiones.obtener_sesiones("l1") == []
    assert [
        s.id_sesion for s in con_libros.sesiones.obtener_sesiones_por_usuario("u1")
    ] == [en_activo.id_sesion]


def test_no_existe_operacion_de_editar_sesion(con_libros):
    assert not hasattr(con_libros.sesiones, "editar_sesion")
