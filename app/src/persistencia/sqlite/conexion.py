import os
import re
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager

CARPETA_MIGRACIONES = os.path.join(os.path.dirname(__file__), "migraciones")
_PATRON_MIGRACION = re.compile(r"^(\d+)_.*\.sql$")


def obtener_conexion(db_path: str) -> sqlite3.Connection:
    """Crea la carpeta contenedora si no existe, abre la conexión y activa las claves foráneas."""
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


@contextmanager
def transaccion(db_path: str) -> Iterator[sqlite3.Connection]:
    """Abre una conexión; confirma los cambios al salir sin error, los revierte si hay
    una excepción y siempre la cierra. Una conexión por operación: así no se comparte
    entre los hilos de la interfaz."""
    conn = obtener_conexion(db_path)
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def _listar_migraciones(carpeta: str) -> list[tuple[int, str]]:
    """Devuelve [(numero, ruta)] ordenado por número. Falla si la carpeta no existe."""
    if not os.path.isdir(carpeta):
        raise FileNotFoundError(f"No existe la carpeta de migraciones: {carpeta}")
    encontradas = []
    for nombre in os.listdir(carpeta):
        coincide = _PATRON_MIGRACION.match(nombre)
        if coincide:
            encontradas.append((int(coincide.group(1)), os.path.join(carpeta, nombre)))
    return sorted(encontradas)


def aplicar_migraciones(db_path: str, carpeta_migraciones: str | None = None) -> None:
    """Aplica las migraciones pendientes; cada una es atómica (todo o nada)."""
    migraciones = _listar_migraciones(carpeta_migraciones or CARPETA_MIGRACIONES)
    conn = obtener_conexion(db_path)
    try:
        version_actual = conn.execute("PRAGMA user_version;").fetchone()[0]
        for numero, ruta in migraciones:
            if numero <= version_actual:
                continue
            with open(ruta, encoding="utf-8") as f:
                script = f.read()
            try:
                # PRAGMA no admite parámetros '?': 'numero' viene de int(), no de texto libre.
                conn.executescript(
                    f"BEGIN;\n{script}\nPRAGMA user_version = {int(numero)};\nCOMMIT;"
                )
            except Exception:
                conn.rollback()
                raise
    finally:
        conn.close()
