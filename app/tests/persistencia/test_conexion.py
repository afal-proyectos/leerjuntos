import sqlite3
from contextlib import closing

import pytest

from persistencia.sqlite.conexion import aplicar_migraciones, obtener_conexion


def test_crea_carpeta_archivo_y_aplica_migraciones(tmp_path):
    db = tmp_path / "subcarpeta" / "prueba.db"  # la carpeta aún no existe
    aplicar_migraciones(str(db))

    assert db.exists()
    with closing(obtener_conexion(str(db))) as conn:
        assert conn.execute("PRAGMA user_version;").fetchone()[0] == 1
        assert conn.execute("PRAGMA foreign_keys;").fetchone()[0] == 1
        tablas = {
            r[0]
            for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        }
    assert {"usuarios", "libros", "sesiones_lectura"} <= tablas


def test_migraciones_idempotentes(tmp_path):
    db = str(tmp_path / "prueba.db")
    aplicar_migraciones(db)
    aplicar_migraciones(db)
    with closing(obtener_conexion(db)) as conn:
        assert conn.execute("PRAGMA user_version;").fetchone()[0] == 1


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
