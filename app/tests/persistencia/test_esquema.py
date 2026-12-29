import sqlite3
from datetime import UTC, datetime

import pytest

from persistencia.sqlite.conexion import aplicar_migraciones, obtener_conexion

AHORA = datetime.now(UTC).isoformat()


@pytest.fixture
def conn(tmp_path):
    db = str(tmp_path / "esquema.db")
    aplicar_migraciones(db)
    conexion = obtener_conexion(db)
    yield conexion
    conexion.close()


def insertar_usuario(conn, id_usuario="u1", apodo="Ana"):
    conn.execute(
        "INSERT INTO usuarios (id_usuario, email, apodo, apodo_clave, clave_hash, "
        "fecha_registro, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            id_usuario,
            f"{id_usuario}@correo.com",
            apodo,
            apodo.casefold(),
            "hash",
            AHORA,
            AHORA,
        ),
    )


def insertar_libro(conn, id_libro="l1", usuario_id="u1", total=200):
    conn.execute(
        "INSERT INTO libros (id_libro, usuario_id, titulo, autor, total_paginas, updated_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (id_libro, usuario_id, "Quijote", "Cervantes", total, AHORA),
    )


def insertar_sesion(conn, id_sesion="s1", estado="GUARDADA", inicio=10, fin=20):
    conn.execute(
        "INSERT INTO sesiones_lectura (id_sesion, libro_id, usuario_id, pagina_inicio, "
        "pagina_fin, estado, updated_at) VALUES (?, 'l1', 'u1', ?, ?, ?, ?)",
        (id_sesion, inicio, fin, estado, AHORA),
    )


def columnas(conn, tabla):
    return {fila[1]: fila for fila in conn.execute(f"PRAGMA table_info({tabla})")}


@pytest.mark.parametrize(
    "tabla, clave",
    [
        ("usuarios", "id_usuario"),
        ("libros", "id_libro"),
        ("sesiones_lectura", "id_sesion"),
        ("notas_sesion", "id_nota"),
    ],
)
def test_clave_primaria_es_texto(conn, tabla, clave):
    col = columnas(conn, tabla)[clave]
    assert col[2] == "TEXT" and col[5] == 1  # tipo y pk


@pytest.mark.parametrize(
    "tabla", ["usuarios", "libros", "sesiones_lectura", "notas_sesion"]
)
def test_columnas_de_sincronizacion(conn, tabla):
    cols = columnas(conn, tabla)
    assert cols["updated_at"][3] == 1  # NOT NULL
    assert cols["deleted_at"][3] == 0  # admite NULL (activo)


def test_sesiones_guarda_los_campos_requeridos(conn):
    esperadas = {
        "pagina_inicio",
        "pagina_fin",
        "inicio_utc",
        "fin_utc",
        "minutos_pausa",
        "estado",
    }
    assert esperadas <= set(columnas(conn, "sesiones_lectura"))


def test_claves_foraneas_declaradas(conn):
    def destinos(tabla):
        return {(f[3], f[2]) for f in conn.execute(f"PRAGMA foreign_key_list({tabla})")}

    assert destinos("libros") == {("usuario_id", "usuarios")}
    assert destinos("sesiones_lectura") == {
        ("libro_id", "libros"),
        ("usuario_id", "usuarios"),
    }
    assert destinos("notas_sesion") == {
        ("sesion_id", "sesiones_lectura"),
        ("usuario_id", "usuarios"),
    }


def test_clave_foranea_se_hace_cumplir(conn):
    with pytest.raises(sqlite3.IntegrityError):
        insertar_libro(conn, usuario_id="no_existe")


@pytest.mark.parametrize("primero, segundo", [("Ana", "ANA"), ("Ñandú", "ñandú")])
def test_apodo_unico_sin_distinguir_mayusculas(conn, primero, segundo):
    insertar_usuario(conn, "u1", primero)
    with pytest.raises(sqlite3.IntegrityError):
        insertar_usuario(conn, "u2", segundo)


def test_indices_requeridos(conn):
    indices = {
        f[0] for f in conn.execute("SELECT name FROM sqlite_master WHERE type='index'")
    }
    assert {
        "idx_libros_usuario",
        "idx_sesiones_libro",
        "idx_sesiones_usuario",
        "ux_notas_sesion_activa",
        "idx_notas_usuario",
    } <= indices


def test_libro_rechaza_total_de_paginas_no_positivo(conn):
    insertar_usuario(conn)
    with pytest.raises(sqlite3.IntegrityError):
        insertar_libro(conn, total=0)


@pytest.mark.parametrize(
    "estado", ["INACTIVA", "LEYENDO", "PAUSADA", "FINALIZADA", "GUARDADA"]
)
def test_sesion_acepta_los_estados_del_dominio(conn, estado):
    insertar_usuario(conn)
    insertar_libro(conn)
    insertar_sesion(conn, estado=estado)


def test_sesion_rechaza_estado_invalido_y_pagina_final_menor(conn):
    insertar_usuario(conn)
    insertar_libro(conn)
    with pytest.raises(sqlite3.IntegrityError):
        insertar_sesion(conn, id_sesion="s2", estado="OTRO")
    with pytest.raises(sqlite3.IntegrityError):
        insertar_sesion(conn, id_sesion="s3", inicio=30, fin=10)


def insertar_nota(conn, id_nota="n1", texto="Idea", borrada=None):
    conn.execute(
        "INSERT INTO notas_sesion (id_nota, sesion_id, usuario_id, texto, "
        "updated_at, deleted_at) VALUES (?, 's1', 'u1', ?, ?, ?)",
        (id_nota, texto, AHORA, borrada),
    )


@pytest.fixture
def con_sesion(conn):
    insertar_usuario(conn)
    insertar_libro(conn)
    insertar_sesion(conn)
    return conn


@pytest.mark.parametrize("texto", ["", "   ", "\n\t"])
def test_nota_rechaza_texto_vacio(con_sesion, texto):
    with pytest.raises(sqlite3.IntegrityError):
        insertar_nota(con_sesion, texto=texto)


def test_una_sola_nota_activa_por_sesion_en_la_base(con_sesion):
    insertar_nota(con_sesion, "n1", borrada=AHORA)
    insertar_nota(con_sesion, "n2")  # la borrada no cuenta
    with pytest.raises(sqlite3.IntegrityError):
        insertar_nota(con_sesion, "n3")
