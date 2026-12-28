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


Error - Mensaje de consola:

(.venv) afal@afal-LOQ-15IAX9:~/Documentos/proyectos_desarrollo/leerjuntos/app$ flet run -r main.py
/home/afal/Documentos/proyectos_desarrollo/leerjuntos/app/src/persistencia/repo_json.py:12: DeprecationWarning: IRepositorioDatos está obsoleto; usa los puertos de dominio.puertos
  from persistencia.repositorio import IRepositorioDatos
Iniciando LeerJuntos Flet UI...
🗄️ Base de datos SQLite lista en: /home/afal/Documentos/proyectos_desarrollo/leerjuntos/app/data/sqlite/leerjuntos.db
[IMPORTANT:flutter/shell/platform/embedder/embedder_surface_gl_impeller.cc(126)] Using the Impeller rendering backend (OpenGLESSDF).
/home/afal/Documentos/proyectos_desarrollo/leerjuntos/app/src/persistencia/repo_json.py:12: DeprecationWarning: IRepositorioDatos está obsoleto; usa los puertos de dominio.puertos
  from persistencia.repositorio import IRepositorioDatos
Iniciando LeerJuntos Flet UI...
🗄️ Base de datos SQLite lista en: /home/afal/Documentos/proyectos_desarrollo/leerjuntos/app/data/sqlite/leerjuntos.db
embedder.cc (2615): 'FlutterEngineRemoveView' returned 'kInvalidArguments'. Remove view info was invalid. The implicit view cannot be removed.

** (com.appveyor.flet:12272): WARNING **: 23:07:01.070: Attempted to set message handler on an FlBinaryMessenger without an engine

** (com.appveyor.flet:12272): WARNING **: 23:07:01.070: Attempted to set message handler on an FlBinaryMessenger without an engine
(.venv) afal@afal-LOQ-15IAX9:~/Documentos/proyectos_desarrollo/leerjuntos/app$ flet run -r main.py
/