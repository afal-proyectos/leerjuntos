import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from persistencia.sqlite.conexion import (
    CARPETA_MIGRACIONES,
    aplicar_migraciones,
    obtener_conexion,
)


def test_crea_carpeta_archivo_y_aplica_migraciones(tmp_path):
    db = tmp_path / "subcarpeta" / "prueba.db"  # la carpeta aún no existe
    aplicar_migraciones(str(db))

    assert db.exists()
    with closing(obtener_conexion(str(db))) as conn:
        assert conn.execute("PRAGMA user_version;").fetchone()[0] == 2
        assert conn.execute("PRAGMA foreign_keys;").fetchone()[0] == 1
        tablas = {
            r[0]
            for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        }
    assert {"usuarios", "libros", "sesiones_lectura", "notas_sesion"} <= tablas


def test_migraciones_idempotentes(tmp_path):
    db = str(tmp_path / "prueba.db")
    aplicar_migraciones(db)
    aplicar_migraciones(db)
    with closing(obtener_conexion(db)) as conn:
        assert conn.execute("PRAGMA user_version;").fetchone()[0] == 2


def test_migracion_rota_no_deja_la_base_a_medias(tmp_path):
    carpeta = tmp_path / "mig"
    carpeta.mkdir()
    (carpeta / "001_ok.sql").write_text("CREATE TABLE a (id TEXT);", encoding="utf-8")
    (carpeta / "002_rota.sql").write_text(
        "CREATE TABLE b (id TEXT);\nCREATE TABLE a (id TEXT);", encoding="utf-8"
    )
    db = str(tmp_path / "prueba.db")

    with pytest.raises(sqlite3.OperationalError):
        aplicar_migraciones(db, str(carpeta))

    with closing(obtener_conexion(db)) as conn:
        assert conn.execute("PRAGMA user_version;").fetchone()[0] == 1
        assert (
            conn.execute("SELECT 1 FROM sqlite_master WHERE name='b'").fetchone()
            is None
        )


def test_falla_si_falta_la_carpeta_de_migraciones(tmp_path):
    with pytest.raises(FileNotFoundError):
        aplicar_migraciones(str(tmp_path / "x.db"), str(tmp_path / "no_existe"))


def test_una_base_en_version_1_se_actualiza_sin_perder_datos(tmp_path):
    carpeta = tmp_path / "solo_001"
    carpeta.mkdir()
    original = Path(CARPETA_MIGRACIONES) / "001_esquema_inicial.sql"
    (carpeta / original.name).write_text(
        original.read_text(encoding="utf-8"), encoding="utf-8"
    )
    db = str(tmp_path / "prueba.db")
    aplicar_migraciones(db, str(carpeta))
    with closing(obtener_conexion(db)) as conn, conn:
        conn.execute(
            "INSERT INTO usuarios (id_usuario, email, apodo, apodo_clave, clave_hash, "
            "fecha_registro, updated_at) VALUES ('u1', 'a@a.cl', 'Ana', 'ana', 'h', "
            "'2026-01-01', '2026-01-01')"
        )

    aplicar_migraciones(db)

    with closing(obtener_conexion(db)) as conn:
        assert conn.execute("PRAGMA user_version;").fetchone()[0] == 2
        assert conn.execute("SELECT apodo FROM usuarios").fetchone()[0] == "Ana"
