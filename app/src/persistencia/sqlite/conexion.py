import os
import sqlite3


def obtener_conexion(db_path: str) -> sqlite3.Connection:
    """
    Crea la carpeta contenedora si no existe, abre la conexión a SQLite,
    activa las claves foráneas y devuelve la conexión.
    """
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def aplicar_migraciones(db_path: str, carpeta_migraciones: str = None) -> None:
    """
    Aplica las migraciones SQL numeradas de forma idempotente usando PRAGMA user_version.
    """
    if carpeta_migraciones is None:
        carpeta_migraciones = os.path.join(os.path.dirname(__file__), "migraciones")

    conn = obtener_conexion(db_path)
    cursor = conn.cursor()

    try:
        # Obtener versión actual del esquema
        cursor.execute("PRAGMA user_version;")
        version_actual = cursor.fetchone()[0]

        # Asegurar que el directorio de migraciones existe
        if not os.path.exists(carpeta_migraciones):
            os.makedirs(carpeta_migraciones, exist_ok=True)
            return

        # Listar archivos de migración .sql ordenados alfabéticamente
        archivos = sorted(
            [f for f in os.listdir(carpeta_migraciones) if f.endswith(".sql")]
        )

        for archivo in archivos:
            # Extraer número de versión del nombre del archivo, ej: "001_inicial.sql" -> 1
            try:
                num_version = int(archivo.split("_")[0])
            except ValueError:
                continue

            if num_version > version_actual:
                ruta_sql = os.path.join(carpeta_migraciones, archivo)
                with open(ruta_sql, "r", encoding="utf-8") as f:
                    script_sql = f.read()

                conn.executescript(script_sql)
                # SQLite PRAGMA user_version does not support parameter binding '?',
                # pero al ser un entero validado con int() y sin interpolar cadenas externas,
                # usamos asignación directa segura de tipo int.
                conn.execute(f"PRAGMA user_version = {int(num_version)};")
                conn.commit()

    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()
