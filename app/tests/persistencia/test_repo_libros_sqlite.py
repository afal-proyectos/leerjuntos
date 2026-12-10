from datetime import UTC, datetime, timedelta

import pytest
from dominio.models_libro import Libro
from persistencia.sqlite.conexion import aplicar_migraciones, transaccion
from persistencia.sqlite.libros import RepositorioLibrosSQLite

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
    ruta = str(tmp_path / "libros.db")
    aplicar_migraciones(ruta)
    with transaccion(ruta) as conn:
        for uid, apodo in (("u1", "Ana"), ("u2", "Beto")):
            conn.execute(
                "INSERT INTO usuarios (id_usuario, email, apodo, apodo_clave, clave_hash, "
                "fecha_registro, updated_at) VALUES (?, ?, ?, ?, 'hash', ?, ?)",
                (uid, f"{uid}@correo.com", apodo, apodo.casefold(), AHORA, AHORA),
            )
    return ruta


@pytest.fixture
def repo(db):
    return RepositorioLibrosSQLite(db, reloj=RelojFalso())


def libro(usuario_id="u1", titulo="Quijote", total=200, **extra):
    return Libro(
        usuario_id=usuario_id,
        titulo=titulo,
        autor="Cervantes",
        genero="Novela",
        total_paginas=total,
        **extra,
    )


def fila(db, sql, params=()):
    with transaccion(db) as conn:
        return conn.execute(sql, params).fetchone()


def test_guardar_y_obtener_por_id_devuelve_los_mismos_datos(repo):
    original = libro(portada_url="http://portada/q.jpg")
    assert repo.guardar_libro(original) is True

    leido = repo.obtener_libro_por_id(original.id_libro)
    assert leido is not None
    assert leido.to_dict() == original.to_dict()


def test_guardar_existente_actualiza_y_cambia_updated_at(repo, db):
    original = libro()
    repo.guardar_libro(original)
    antes = fila(
        db, "SELECT updated_at FROM libros WHERE id_libro = ?", (original.id_libro,)
    )[0]

    original.titulo = "Don Quijote"
    repo.guardar_libro(original)

    despues = fila(
        db, "SELECT updated_at FROM libros WHERE id_libro = ?", (original.id_libro,)
    )[0]
    assert despues != antes
    assert repo.obtener_libro_por_id(original.id_libro).titulo == "Don Quijote"
    assert len(repo.obtener_libros("u1")) == 1  # actualizó, no duplicó


def test_editar_cambia_campos_sin_perder_sesiones(repo, db):
    original = libro()
    repo.guardar_libro(original)
    with transaccion(db) as conn:
        conn.execute(
            "INSERT INTO sesiones_lectura (id_sesion, libro_id, usuario_id, pagina_inicio, "
            "pagina_fin, estado, updated_at) VALUES ('s1', ?, 'u1', 0, 10, 'GUARDADA', ?)",
            (original.id_libro, AHORA),
        )

    original.titulo, original.autor, original.genero = "Nuevo", "Otro", "Ensayo"
    original.total_paginas, original.portada_url = 300, "http://nueva.jpg"
    assert repo.editar_libro(original) is True

    leido = repo.obtener_libro_por_id(original.id_libro)
    assert leido.to_dict() == original.to_dict()
    assert (
        fila(
            db,
            "SELECT COUNT(*) FROM sesiones_lectura WHERE libro_id = ?",
            (original.id_libro,),
        )[0]
        == 1
    )


def test_editar_libro_inexistente_o_borrado_devuelve_false(repo):
    assert repo.editar_libro(libro()) is False
    borrado = libro()
    repo.guardar_libro(borrado)
    repo.borrar_libro(borrado.id_libro)
    assert repo.editar_libro(borrado) is False


def test_borrar_marca_deleted_at_y_oculta_el_libro(repo, db):
    l = libro()
    repo.guardar_libro(l)

    assert repo.borrar_libro(l.id_libro) is True

    assert repo.obtener_libro_por_id(l.id_libro) is None
    assert repo.obtener_libros("u1") == []
    assert (
        fila(db, "SELECT deleted_at FROM libros WHERE id_libro = ?", (l.id_libro,))[0]
        is not None
    )
    assert repo.borrar_libro(l.id_libro) is False  # ya estaba borrado
    assert repo.borrar_libro("no-existe") is False


def test_obtener_libros_solo_del_usuario_y_no_borrados(repo):
    a1, a2, b1 = libro("u1", "A1"), libro("u1", "A2"), libro("u2", "B1")
    for l in (a1, a2, b1):
        repo.guardar_libro(l)
    repo.borrar_libro(a2.id_libro)

    assert [l.titulo for l in repo.obtener_libros("u1")] == ["A1"]
    assert [l.titulo for l in repo.obtener_libros("u2")] == ["B1"]
    assert repo.obtener_libros("nadie") == []


def test_obtener_libro_por_id_inexistente_devuelve_none(repo):
    assert repo.obtener_libro_por_id("no-existe") is None
