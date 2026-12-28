git pull
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
cd app
pytest
flet run main.py

Y este recorrido corto, con internet:

Crear cuenta e ingresar.
Agregar un libro buscándolo y comprobar que la portada aparece (en Linux los nombres de archivo distinguen mayúsculas, así que es una buena prueba para la caché).
Editar el libro (incluida la URL de portada) y eliminarlo.
Registrar una sesión con cronómetro y una manual, y descartar una.
Abrir las estadísticas.
Cerrar y reabrir la app.

Anota en 00_docuementos_complemenrarios/01_prueba_humo_linux.md la fecha, el resultado y cualquier librería del sistema que haya pedido Flet. Si no tienes el equipo disponible, el criterio permite registrar de nuevo la excepción con fecha.

## Sprint 1.1 — prueba de humo (27 y 28 diciembre 2026)

- **Equipo:** Linux Mint, mismo portátil (dual boot).
- **Resultado:** la app funciona: libros buscados y manuales, portadas (descarga y cambio de URL), sesiones con cronómetro y manuales, descartar sesiones y eliminar libros, estadísticas. `pytest` pasa.
- **Incidente:** al cerrar y reabrir con `flet run -r main.py`, tras iniciar sesión solo se veía la barra inferior. Causa probable: con `--recursive`, Flet vigila toda la carpeta `app/` y en Linux reinicia el proceso al detectar lecturas de archivos (la consola mostraba `main()` ejecutándose dos veces). En la web y en Windows no ocurre.
- **Verificación:** con `flet run main.py` (sin `-r`) y con `python main.py` el problema [no se repite / se repite].
- **Recomendación:** en Linux, desarrollar sin `-r` o iniciar con `python main.py`.

Y en el README.md, cuando toques los comandos, agrega una línea que diga que flet run -r puede reiniciar la app en Linux y que para probar se use flet run main.py.

