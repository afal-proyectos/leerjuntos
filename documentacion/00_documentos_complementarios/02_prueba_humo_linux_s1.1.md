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


Por lo que muestras, no parece un fallo del código de la app sino del modo en que la ejecutaste: flet run -r. Es una hipótesis fuerte, no una certeza, y se confirma en dos minutos (abajo).

Qué apunta a ese modo de ejecución

1. Tu consola muestra dos veces Iniciando LeerJuntos Flet UI... en una sola ejecución. main() corrió dos veces, o sea que el proceso Python se reinició solo. Eso no lo hace tu código.

2. -r (--recursive) vigila todos los archivos de app/ y reinicia la app cuando detecta cambios. Su documentación oficial dice que "a reload restarts your app's process". Hay un problema conocido de Flet (issue #3097): en Linux, el vigilante reacciona incluso cuando un archivo solo se abre o se lee, no solo cuando se modifica. Tu app lee de continuo la base SQLite, las imágenes de data/portadas/ y los módulos de las vistas, que se importan al vuelo con importlib al hacer login. En Windows ese tipo de evento no existe. No sé si tu versión de Flet ya trae el arreglo, por eso lo planteo como hipótesis.

3. Un reinicio explica lo que viste. Después de reiniciarse, la sesión nueva queda con el esqueleto de la app (la barra inferior) y sin el contenido de la vista de inicio.

4. Todo lo demás encaja:

En Firefox funcionó: la web la corres como flet run main.py --web (según tu README), sin -r.
En Windows funciona: no hay esos eventos de lectura.
Los datos están bien: los viste en la web tal como los dejaste.

Los mensajes FlutterEngineRemoveView y FlBinaryMessenger without an engine aparecen en el cierre de la ventana, y probablemente son ruido del cliente de Flutter, no la causa. Tampoco puedo explicar con certeza por qué la primera vez salió bien: probablemente dependió de qué archivos estaban ya en caché (__pycache__) y del momento exacto.

Cómo confirmarlo

En Linux, desde app/, cierra todo y ejecuta sin -r:

bash
flet run main.py
Mira la consola mientras inicias sesión. Si no aparece una segunda línea Iniciando LeerJuntos Flet UI..., no hubo reinicio.
Cierra y vuelve a abrir tres o cuatro veces, como antes.
Si funciona siempre, queda confirmado. Prueba también python main.py, que se parece más a cómo usarán la app los usuarios finales, sin modo de desarrollo.

Si aun así falla, el siguiente sospechoso es el renderizado del cliente en tu portátil (la consola dice que usa Impeller con OpenGL, y tienes gráfica híbrida). En ese caso prueba una sola vez:

bash
LIBGL_ALWAYS_SOFTWARE=1 flet run main.py

Y me cuentas qué pasa.

Qué hacer con HU-1.8

Si el paso anterior funciona, el criterio de Linux queda cumplido. Anota en 01_prueba_humo_linux.md algo como esto, con la fecha y completando lo que corresponda:

markdown
## Sprint 1.1 — prueba de humo (diciembre 2026)

- **Equipo:** Linux Mint, mismo portátil (dual boot).
- **Resultado:** la app funciona: libros buscados y manuales, portadas (descarga y cambio de URL), sesiones con cronómetro y manuales, descartar sesiones y eliminar libros, estadísticas. `pytest` pasa.
- **Incidente:** al cerrar y reabrir con `flet run -r main.py`, tras iniciar sesión solo se veía la barra inferior. Causa probable: con `--recursive`, Flet vigila toda la carpeta `app/` y en Linux reinicia el proceso al detectar lecturas de archivos (la consola mostraba `main()` ejecutándose dos veces). En la web y en Windows no ocurre.
- **Verificación:** [completar] con `flet run main.py` (sin `-r`) el problema [no se repite / se repite].
- **Recomendación:** en Linux, desarrollar sin `-r`.

Y en el README.md, cuando toques los comandos, agrega una línea que diga que flet run -r puede reiniciar la app en Linux y que para probar se use flet run main.py.

Cuéntame el resultado del flet run main.py. Con eso cierras la prueba de humo y, cuando el Sprint 1.1 esté completo, pasamos a HU-1.9 en un chat nuevo.