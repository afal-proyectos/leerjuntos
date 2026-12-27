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