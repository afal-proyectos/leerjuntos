import os
import sys
import unittest

# Añadir directorio 'src' al path de Python
BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(os.path.join(BASE, "src"))

from persistencia.sqlite.conexion import obtener_conexion, aplicar_migraciones

class TestConexionSQLite(unittest.TestCase):
    def setUp(self):
        self.db_path = os.path.join(BASE, "data", "sqlite", "test_leerjuntos.db")
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_crear_conexion_y_migraciones(self):
        # Aplicar migraciones crea la BD y ejecuta la versión 001
        aplicar_migraciones(self.db_path)
        
        conn = obtener_conexion(self.db_path)
        cursor = conn.cursor()

        # Verificar versión del esquema
        cursor.execute("PRAGMA user_version;")
        version = cursor.fetchone()[0]
        self.assertEqual(version, 1)

        # Verificar que las tablas existen
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name IN ('usuarios', 'libros', 'sesiones_lectura');")
        tablas = [row[0] for row in cursor.fetchall()]
        self.assertIn("usuarios", tablas)
        self.assertIn("libros", tablas)
        self.assertIn("sesiones_lectura", tablas)

        # Verificar claves foráneas activadas
        cursor.execute("PRAGMA foreign_keys;")
        fk = cursor.fetchone()[0]
        self.assertEqual(fk, 1)

        conn.close()

    def test_migraciones_idempotentes(self):
        # Aplicar dos veces seguidas no debe fallar ni alterar la versión final
        aplicar_migraciones(self.db_path)
        aplicar_migraciones(self.db_path)

        conn = obtener_conexion(self.db_path)
        cursor = conn.cursor()
        cursor.execute("PRAGMA user_version;")
        version = cursor.fetchone()[0]
        self.assertEqual(version, 1)
        conn.close()

if __name__ == "__main__":
    unittest.main()
