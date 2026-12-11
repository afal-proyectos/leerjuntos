import sqlite3
from datetime import UTC, datetime, timedelta

import pytest
from dominio.models_sesion import EstadoSesion, SesionLectura
from persistencia.sqlite.conexion import aplicar_migraciones, transaccion
from persistencia.sqlite.sesiones import RepositorioSesionesSQLite

AHORA = datetime(2026, 1, 1, tzinfo=UTC).isoformat()


class RelojFalso:
    """Avanza un minuto en cada lectura: updated_at siempre cambia entre operaciones."""

    def __init__(self):
        self._t = datetime(2026, 1, 1, tzinfo=UTC)

    def __call__(self):
        self._t += timedelta(minutes=1)
        return self._t


@pytest.fixture
def db(tmp_path):
    ruta = str(tmp_path / "sesiones.db")
    aplicar_migraciones(ruta)
    with transaccion(ruta) as conn:
        for uid, apodo in (("u1", "Ana"), ("u2", "Beto")):
            conn.execute(
                "INSERT INTO usuarios (id_usuario, email, apodo, apodo_clave, clave_hash, "
                "fecha_registro, updated_at) VALUES (?, ?, ?, ?, 'hash', ?, ?)",
                (uid, f"{uid}@correo.com", apodo, apodo.casefold(), AHORA, AHORA),
            )
        for lid, uid in (("l1", "u1"), ("l2", "u1"), ("l3", "u2")):
            conn.execute(
                "INSERT INTO libros (id_libro, usuario_id, titulo, autor, total_paginas, updated_at) "
                "VALUES (?, ?, 'T', 'A', 500, ?)",
                (lid, uid, AHORA),
            )
    return ruta


@pytest.fixture
def repo(db):
    return RepositorioSesionesSQLite(db, reloj=RelojFalso())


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


def fila(db, sql, params=()):
    with transaccion(db) as conn:
        return conn.execute(sql, params).fetchone()


def test_registrar_y_recuperar_conserva_todos_los_datos(repo):
    original = sesion()
    assert repo.registrar_sesion(original) is True

    (leida,) = repo.obtener_sesiones("l1")
    assert leida.id_sesion == original.id_sesion
    assert (leida.libro_id, leida.usuario_id) == ("l1", "u1")
    assert (leida.pagina_inicio, leida.pagina_fin) == (0, 20)
    assert leida.minutos_pausa == 2.5
    assert leida.estado == EstadoSesion.GUARDADA
    assert leida.inicio_utc == original.inicio_utc
    assert leida.fin_utc == original.fin_utc


def test_las_fechas_recuperadas_son_datetime_con_zona_utc(repo):
    repo.registrar_sesion(sesion())
    (leida,) = repo.obtener_sesiones("l1")
    for fecha in (leida.inicio_utc, leida.fin_utc):
        assert isinstance(fecha, datetime)
        assert fecha.utcoffset() == timedelta(0)


def test_sesion_sin_fin_conserva_los_nulos(repo):
    s = SesionLectura(libro_id="l1", usuario_id="u1", pagina_inicio=5)
    repo.registrar_sesion(s)
    (leida,) = repo.obtener_sesiones("l1")
    assert (leida.pagina_fin, leida.inicio_utc, leida.fin_utc) == (None, None, None)
    assert leida.estado == EstadoSesion.INACTIVA


def test_fecha_sin_zona_horaria_se_rechaza(repo):
    s = sesion()
    s.inicio_utc = datetime(2026, 3, 5, 10, 0)  # sin tzinfo
    with pytest.raises(ValueError):
        repo.registrar_sesion(s)


def test_registrar_existente_reemplaza_y_cambia_updated_at(repo, db):
    s = sesion(estado=EstadoSesion.FINALIZADA)
    repo.registrar_sesion(s)
    antes = fila(
        db,
        "SELECT updated_at FROM sesiones_lectura WHERE id_sesion = ?",
        (s.id_sesion,),
    )[0]

    s.estado = EstadoSesion.GUARDADA
    repo.registrar_sesion(s)

    despues = fila(
        db,
        "SELECT updated_at FROM sesiones_lectura WHERE id_sesion = ?",
        (s.id_sesion,),
    )[0]
    assert despues != antes
    sesiones = repo.obtener_sesiones("l1")
    assert len(sesiones) == 1 and sesiones[0].estado == EstadoSesion.GUARDADA


def test_obtener_sesiones_solo_del_libro_y_no_borradas(repo):
    a, b, otro = sesion("l1"), sesion("l1", inicio=20, fin=40), sesion("l2")
    for s in (a, b, otro):
        repo.registrar_sesion(s)
    repo.borrar_sesion(b.id_sesion)

    assert [s.id_sesion for s in repo.obtener_sesiones("l1")] == [a.id_sesion]
    assert [s.id_sesion for s in repo.obtener_sesiones("l2")] == [otro.id_sesion]
    assert repo.obtener_sesiones("no-existe") == []


def test_obtener_por_usuario_junta_todos_sus_libros(repo):
    s1, s2, ajena = sesion("l1"), sesion("l2"), sesion("l3", usuario_id="u2")
    for s in (s1, s2, ajena):
        repo.registrar_sesion(s)

    ids = {s.id_sesion for s in repo.obtener_sesiones_por_usuario("u1")}
    assert ids == {s1.id_sesion, s2.id_sesion}
    assert repo.obtener_sesiones_por_usuario("nadie") == []


def test_borrar_marca_deleted_at_y_deja_de_contar(repo, db):
    s = sesion()
    repo.registrar_sesion(s)

    assert repo.borrar_sesion(s.id_sesion) is True

    assert repo.obtener_sesiones("l1") == []
    assert repo.obtener_sesiones_por_usuario("u1") == []
    assert (
        fila(
            db,
            "SELECT deleted_at FROM sesiones_lectura WHERE id_sesion = ?",
            (s.id_sesion,),
        )[0]
        is not None
    )
    assert repo.borrar_sesion(s.id_sesion) is False  # ya estaba borrada
    assert repo.borrar_sesion("no-existe") is False


def test_no_existe_operacion_de_editar_sesion(repo):
    assert not hasattr(repo, "editar_sesion")


def test_registrar_sesion_de_libro_inexistente_lanza_error_de_integridad(repo):
    with pytest.raises(sqlite3.IntegrityError):
        repo.registrar_sesion(sesion(libro_id="no-existe"))


def test_las_sesiones_de_un_libro_borrado_dejan_de_verse_pero_siguen_en_la_tabla(
    repo, db
):
    s_borrado, s_activo = sesion("l1"), sesion("l2")
    repo.registrar_sesion(s_borrado)
    repo.registrar_sesion(s_activo)

    with transaccion(db) as conn:  # borrado lógico del libro l1
        conn.execute("UPDATE libros SET deleted_at = ? WHERE id_libro = 'l1'", (AHORA,))

    assert repo.obtener_sesiones("l1") == []
    assert [s.id_sesion for s in repo.obtener_sesiones_por_usuario("u1")] == [
        s_activo.id_sesion
    ]
    assert (
        fila(db, "SELECT COUNT(*) FROM sesiones_lectura WHERE libro_id = 'l1'")[0] == 1
    )
