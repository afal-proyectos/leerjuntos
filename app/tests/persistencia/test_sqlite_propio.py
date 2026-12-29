"""Lo que solo ocurre en SQLite: columnas de sincronización, filas conservadas y errores de la base."""

import sqlite3
from datetime import UTC, datetime

import pytest

from dominio.models_libro import Libro
from dominio.models_nota import NotaSesion
from dominio.models_sesion import SesionLectura
from dominio.models_usuario import Usuario
from dominio.seguridad import encriptar_contrasena
from dominio.servicio_autenticacion import ServicioAutenticacion


def libro(id_libro="l1", usuario_id="u1"):
    return Libro(
        usuario_id=usuario_id,
        titulo="Quijote",
        autor="Cervantes",
        genero="Novela",
        total_paginas=200,
        id_libro=id_libro,
    )


def sesion(libro_id="l1"):
    s = SesionLectura(libro_id=libro_id, usuario_id="u1", pagina_inicio=0)
    s.inicio_utc = datetime(2026, 3, 5, 10, 0, tzinfo=UTC)
    return s


# --- libros ---
def test_guardar_libro_existente_cambia_updated_at(sqlite_lectores, fila):
    repos, db = sqlite_lectores, sqlite_lectores.db_path
    l = libro()
    repos.libros.guardar_libro(l)
    antes = fila(db, "SELECT updated_at FROM libros WHERE id_libro = 'l1'")[0]

    l.titulo = "Don Quijote"
    repos.libros.guardar_libro(l)

    assert fila(db, "SELECT updated_at FROM libros WHERE id_libro = 'l1'")[0] != antes


def test_borrar_libro_marca_deleted_at_y_la_fila_sigue_en_la_tabla(
    sqlite_lectores, fila
):
    repos, db = sqlite_lectores, sqlite_lectores.db_path
    repos.libros.guardar_libro(libro())

    repos.libros.borrar_libro("l1")

    assert repos.libros.obtener_libro_por_id("l1") is None
    assert (
        fila(db, "SELECT deleted_at FROM libros WHERE id_libro = 'l1'")[0] is not None
    )
    assert fila(db, "SELECT COUNT(*) FROM libros")[0] == 1


# --- sesiones ---
def test_registrar_sesion_existente_cambia_updated_at(sqlite_lectores, fila):
    repos, db = sqlite_lectores, sqlite_lectores.db_path
    repos.libros.guardar_libro(libro())
    s = sesion()
    repos.sesiones.registrar_sesion(s)
    antes = fila(
        db,
        "SELECT updated_at FROM sesiones_lectura WHERE id_sesion = ?",
        (s.id_sesion,),
    )[0]

    repos.sesiones.registrar_sesion(s)

    assert (
        fila(
            db,
            "SELECT updated_at FROM sesiones_lectura WHERE id_sesion = ?",
            (s.id_sesion,),
        )[0]
        != antes
    )


def test_borrar_sesion_marca_deleted_at_y_la_fila_sigue_en_la_tabla(
    sqlite_lectores, fila
):
    repos, db = sqlite_lectores, sqlite_lectores.db_path
    repos.libros.guardar_libro(libro())
    s = sesion()
    repos.sesiones.registrar_sesion(s)

    repos.sesiones.borrar_sesion(s.id_sesion)

    assert (
        fila(
            db,
            "SELECT deleted_at FROM sesiones_lectura WHERE id_sesion = ?",
            (s.id_sesion,),
        )[0]
        is not None
    )
    assert fila(db, "SELECT COUNT(*) FROM sesiones_lectura")[0] == 1


def test_las_sesiones_de_un_libro_borrado_siguen_en_la_tabla(sqlite_lectores, fila):
    repos, db = sqlite_lectores, sqlite_lectores.db_path
    repos.libros.guardar_libro(libro())
    repos.sesiones.registrar_sesion(sesion())

    repos.libros.borrar_libro("l1")

    assert repos.sesiones.obtener_sesiones("l1") == []
    assert (
        fila(db, "SELECT COUNT(*) FROM sesiones_lectura WHERE libro_id = 'l1'")[0] == 1
    )


def test_fecha_sin_zona_horaria_se_rechaza(sqlite_lectores):
    sqlite_lectores.libros.guardar_libro(libro())
    s = sesion()
    s.inicio_utc = datetime(2026, 3, 5, 10, 0)  # sin tzinfo
    with pytest.raises(ValueError):
        sqlite_lectores.sesiones.registrar_sesion(s)


def test_registrar_sesion_de_libro_inexistente_lanza_error_de_integridad(
    sqlite_lectores,
):
    with pytest.raises(sqlite3.IntegrityError):
        sqlite_lectores.sesiones.registrar_sesion(sesion(libro_id="no-existe"))


# --- usuarios ---
def test_guardar_usuario_existente_cambia_updated_at(sqlite, fila):
    u = Usuario(email="ana@correo.com", apodo="Ana", clave_hash="h")
    sqlite.usuarios.guardar_usuario(u)
    antes = fila(
        sqlite.db_path,
        "SELECT updated_at FROM usuarios WHERE id_usuario = ?",
        (u.id_usuario,),
    )[0]

    u.email = "nuevo@correo.com"
    sqlite.usuarios.guardar_usuario(u)

    assert (
        fila(
            sqlite.db_path,
            "SELECT updated_at FROM usuarios WHERE id_usuario = ?",
            (u.id_usuario,),
        )[0]
        != antes
    )


def test_la_contrasena_se_guarda_solo_como_hash(sqlite, fila):
    servicio = ServicioAutenticacion(repo_usuarios=sqlite.usuarios)
    exito, _, _ = servicio.registrar_usuario("lucas@correo.com", "Lucas", "clave123")
    assert exito is True

    registro = fila(sqlite.db_path, "SELECT * FROM usuarios WHERE apodo = 'Lucas'")
    assert "clave123" not in " ".join(str(campo) for campo in registro)
    assert fila(
        sqlite.db_path, "SELECT clave_hash FROM usuarios WHERE apodo = 'Lucas'"
    )[0] == encriptar_contrasena("clave123")


# --- notas ---
def nota_guardada(repos):
    repos.libros.guardar_libro(libro())
    s = sesion()
    repos.sesiones.registrar_sesion(s)
    n = NotaSesion(sesion_id=s.id_sesion, usuario_id="u1", texto="Idea")
    repos.notas.guardar_nota(n)
    return n


def columna_nota(fila, db, columna, id_nota):
    # `columna` es un nombre fijo escrito en estas pruebas, no texto del usuario
    sql = f"SELECT {columna} FROM notas_sesion WHERE id_nota = ?"
    return fila(db, sql, (id_nota,))[0]


def test_editar_nota_cambia_updated_at(sqlite_lectores, fila):
    repos, db = sqlite_lectores, sqlite_lectores.db_path
    n = nota_guardada(repos)
    antes = columna_nota(fila, db, "updated_at", n.id_nota)

    n.cambiar_texto("Otra idea")
    repos.notas.guardar_nota(n)

    assert columna_nota(fila, db, "updated_at", n.id_nota) != antes


def test_borrar_nota_marca_deleted_at_y_la_fila_sigue_en_la_tabla(
    sqlite_lectores, fila
):
    repos, db = sqlite_lectores, sqlite_lectores.db_path
    n = nota_guardada(repos)

    repos.notas.borrar_nota(n.id_nota)

    assert columna_nota(fila, db, "deleted_at", n.id_nota) is not None


def test_nota_de_sesion_inexistente_lanza_error_de_integridad(sqlite_lectores):
    n = NotaSesion(sesion_id="no-existe", usuario_id="u1", texto="Idea")
    with pytest.raises(sqlite3.IntegrityError):
        sqlite_lectores.notas.guardar_nota(n)
