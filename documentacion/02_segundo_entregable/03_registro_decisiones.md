# Registro de decisiones — Leer Juntos

Cada entrada dice qué se decidió, por qué y qué alternativas se descartaron.
Las tres primeras son las del enmarcado del Sprint 0.1; las siguientes surgieron durante el sprint.

---

## D-001 · Sin ORM: `sqlite3` de la librería estándar

- **Fecha:** diciembre 2026 · **Sprint:** 0.1
- **Decisión:** la persistencia local usa `sqlite3` con consultas parametrizadas (`?`). El esquema se versiona con `PRAGMA user_version` y migraciones SQL numeradas (`001_*.sql`, `002_*.sql`), cada una atómica.
- **Por qué:** el modelo de datos es pequeño y el dominio ya tiene sus propias entidades; un ORM sumaría una dependencia y una segunda forma de describir los datos. Escribir el SQL a mano deja claro qué viaja a Supabase en la fase 2.
- **Alternativas descartadas:** SQLAlchemy y otros ORM (más dependencias y abstracción de la que el proyecto necesita hoy).
- **Consecuencias:** el SQL se escribe y se prueba a mano. Única excepción a "sin f-strings en SQL": `PRAGMA user_version = N`, que no admite parámetros; `N` viene de `int()`, nunca de texto libre.

## D-002 · Puertos por agregado, dentro del dominio

- **Fecha:** diciembre 2026 · **Sprint:** 0.1
- **Decisión:** `IRepositorioDatos` se divide en cinco puertos (`RepositorioLibros`, `RepositorioSesiones`, `RepositorioUsuarios`, `RepositorioGrupos`, `RepositorioMensajes`) que viven en `dominio/puertos/`. La persistencia los implementa; el dominio no importa nada de `persistencia`, `flet`, `supabase` ni `sqlite3`.
- **Por qué:** cada servicio depende solo de lo que usa, es fácil de probar con repositorios en memoria y se puede cambiar de almacenamiento reemplazando un adaptador.
- **Alternativas descartadas:** un único repositorio general (obliga a todos a conocer todo) y puertos ubicados en `persistencia/` (invierte la dependencia).
- **Consecuencias:** `main.py` es el único lugar que conoce las implementaciones. Los adaptadores de memoria y SQLite se validan con las mismas pruebas de contrato. `persistencia/repositorio.py` queda como alias obsoleto hasta retirar los repositorios JSON, Supabase e híbrido.

## D-003 · Ruta provisoria del archivo SQLite

- **Fecha:** diciembre 2026 · **Sprint:** 0.1
- **Decisión:** el archivo vive en `app/data/sqlite/leerjuntos.db`, fuera de Git. La ruta se define en un solo lugar (`RUTA_SQLITE` en `main.py`) y se inyecta a los adaptadores.
- **Por qué:** permite avanzar sin decidir todavía dónde guarda datos la versión instalable.
- **Alternativas descartadas:** fijar ya la carpeta de datos del sistema (depende del empaquetado de la fase 6).
- **Consecuencias:** al cerrar el proyecto se reemplaza por la ruta del sistema en Windows (por ejemplo con `platformdirs`) cambiando solo esa línea.

## D-004 · El apodo único se compara con `apodo_clave`, calculada en el dominio

- **Sprint:** 0.1 (HU-0.6 y HU-0.9)
- **Decisión:** `calcular_apodo_clave` normaliza con NFKC y `casefold` y quita espacios en los extremos. La base tiene una columna `apodo_clave` con índice único. La tilde **sí distingue** apodos (`Jose` y `José` son distintos).
- **Por qué:** `COLLATE NOCASE` de SQLite solo ignora mayúsculas ASCII y diverge de la regla del dominio con `ñ`. La tilde es un acto consciente que cambia el significado; las mayúsculas y los espacios no.
- **Consecuencias:** memoria y SQLite aplican la misma regla; la regla se prueba en el dominio y en el contrato de usuarios.

## D-005 · Borrado lógico y sesiones de libros borrados

- **Sprint:** 0.1 (HU-0.7 y HU-0.8)
- **Decisión:** borrar un libro o una sesión marca `deleted_at`; la fila se conserva. Las sesiones de un libro borrado **no se pueden guardar** (el dominio lo rechaza) y **dejan de verse** en `obtener_sesiones` y `obtener_sesiones_por_usuario`. Guardar de nuevo un registro borrado no lo revive.
- **Por qué:** las estadísticas no deben contar libros que el lector quitó, y el borrado lógico prepara la sincronización de la fase 2.
- **Consecuencias:** hay que revisar el comportamiento de "revivir" cuando se diseñen los conflictos de sincronización.

## D-006 · El total de páginas no puede bajar de la página más avanzada leída

- **Sprint:** 0.1 (HU-0.7)
- **Decisión:** `ControladorLectura.editar_libro` lanza `ValueError` si el nuevo total es menor que la página más avanzada de las sesiones activas del libro.
- **Por qué:** evita datos inconsistentes (porcentajes sobre 100 %).
- **Consecuencias:** la interfaz debe mostrar el mensaje cuando exista el botón de editar (fase 1).

## D-007 · Una conexión SQLite por operación

- **Sprint:** 0.1 (HU-0.7)
- **Decisión:** cada operación abre su conexión con `transaccion()`, que confirma, revierte si hay error y siempre cierra.
- **Por qué:** Flet atiende eventos en hilos distintos y una conexión compartida entre hilos es frágil.
- **Consecuencias:** costo mínimo para una app de escritorio. Si algún día pesa, se evalúa un grupo de conexiones.

## D-008 · Fechas siempre en UTC con zona horaria

- **Sprint:** 0.1 (HU-0.8)
- **Decisión:** las fechas se guardan como texto ISO 8601 en UTC y se devuelven como `datetime` con zona. Una fecha sin zona se rechaza con `ValueError`.
- **Por qué:** convertir una fecha sin zona sería adivinar y corrompería datos en silencio.

## D-009 · Versión Android con Dart y Flutter, después de la v1

- **Fecha:** diciembre 2026 · **Sprint:** 1.1
- **Decisión:** la versión Android se desarrollará con Dart y Flutter una vez terminada la v1 de Windows, reproduciendo el comportamiento de la versión Python mediante un contrato compartido: esquema SQL, reglas de dominio con vectores de prueba y sincronización con Supabase.
- **Por qué:** objetivo de aprendizaje y de portafolio; Flutter y Supabase tienen soporte oficial.
- **Alternativas consideradas:** empaquetar la misma app con Flet para Android (una sola base de código; quedaría por evaluar con una prueba previa).
- **Consecuencias:** habrá dos bases de código. Desde ahora hay que mantener un contrato y vectores de prueba compartidos (primera oportunidad: el objeto de valor `PosicionDeLectura` del Sprint 1.2). Nada de Android entra en la v1.

## D-010 · Open Library como catálogo de libros

- **Fecha:** diciembre 2026 · **Sprint:** 1.1
- **Decisión:** el catálogo externo es Open Library, consultado con `urllib` de la librería estándar, identificando la app con `User-Agent` (nombre y correo del proyecto). Se piden solo `key`, `title`, `author_name`, `number_of_pages_median` y `cover_i`, hasta 10 resultados, con tiempo de espera y a lo más una solicitud por segundo.
- **Por qué:** es gratuita, no exige clave y respeta la regla del brief de que los secretos no viven en el cliente.
- **Alternativas descartadas:** Google Books (exige una clave en cada solicitud, que quedaría expuesta en una app de escritorio, y su cuota se comparte entre todos los usuarios).
- **Consecuencias:** Open Library no entrega un género fiable: su campo `subject` mezcla series, personajes, lugares e idiomas (la spike mostró valores como "Elves" o "Spanish language books"), y precargarlo ensuciaría las estadísticas por género. El género no se precarga y lo escribe el lector; por eso tampoco se pide `subject`. La portada y las páginas faltan con frecuencia (en la spike, la portada faltó en 5 de 10 resultados en español), así que el formulario manual siempre está disponible.

## D-011 · Puertos `CatalogoLibros` y `AlmacenPortadas`, adaptadores en `externos/`

- **Fecha:** diciembre 2026 · **Sprint:** 1.1
- **Decisión:** el dominio declara dos puertos nuevos: `CatalogoLibros` (`buscar`, con el error `CatalogoNoDisponible` y el objeto de valor `DatosLibro`) y `AlmacenPortadas` (`guardar`, `obtener` y `quitar`). Sus adaptadores (`CatalogoOpenLibrary`, `CatalogoMemoria`, `AlmacenPortadasLocal`) viven en una carpeta nueva, `app/src/externos/`, y `main.py` los compone.
- **Por qué:** mantiene el dominio sin red ni disco y permite probar sin internet inyectando la función de descarga.
- **Alternativas descartadas:** llamar a `urllib` desde las vistas (acopla la interfaz a internet y no se puede probar); poner los adaptadores en `persistencia/` (no persisten un agregado); usar `requests` (una dependencia más sin necesidad).
- **Consecuencias:** `tests/dominio/test_arquitectura.py` comprueba automáticamente que el dominio no importa `urllib`, `http`, `externos`, `persistencia`, `flet`, `supabase` ni `sqlite3`. La orquestación de las descargas en segundo plano (`CargadorPortadas`) vive en `presentacion/`, porque los hilos no son del dominio.

## D-012 · Portadas con caché local

- **Fecha:** diciembre 2026 · **Sprint:** 1.1
- **Decisión:** el libro guarda la URL de la portada (`libros.portada_url`) y la imagen se cachea en `app/data/portadas/<id_libro>.<jpg|png|webp>`, fuera de Git. La ruta es provisoria y se define en `main.py`, como la de SQLite. Solo se descarga por `https` (también en las redirecciones), con tiempo de espera, tamaño máximo de 2 MB y comprobación del contenido real (la extensión sale de los primeros bytes, nunca de la URL). Las descargas se hacen en segundo plano, de una en una; si fallan, el libro se guarda igual y se muestra un marcador del mismo tamaño.
- **Por qué:** las portadas siguen viéndose sin internet, no se sube nada a Supabase Storage (brief, sección 8) y a la sincronización de la fase 2 solo viaja una URL.
- **Alternativas descartadas:** Supabase Storage (reabre una decisión del brief y suma costo); guardar la imagen dentro de SQLite (infla la base y la sincronización); descargarla cada vez (sin modo sin conexión).
- **Consecuencias:** el lector puede cambiar la portada pegando una URL `https` en el diálogo de edición (vacía la quita); la app solicita esa URL directamente, por lo que el servidor de destino ve la IP del lector. Lo mismo ocurre con las portadas de Open Library, que redirige a archive.org. No se envía el correo de contacto a servidores elegidos por el lector. Al borrar un libro el archivo se conserva (el borrado es lógico); la limpieza de portadas huérfanas queda en el backlog. La regla "portada vacía o https" vive en el dominio (`es_url_portada_valida`). A tener presente en la fase 3: al mostrar libros de otros miembros, la app de quien mira descargaría esa URL.

## D-013 · Sin editar ni eliminar libros, ni descartar sesiones, con una sesión en curso

- **Fecha:** diciembre 2026 · **Sprint:** 1.1
- **Decisión:** mientras hay una sesión activa (leyendo o en pausa) no se puede editar ni eliminar ningún libro, ni descartar ninguna sesión, sea del libro activo o de otro; la interfaz muestra un aviso y no abre el diálogo.
- **Por qué:** la sesión en curso no se guarda hasta finalizar; cambiar el total de páginas o borrar el libro en ese momento la dejaría apuntando a datos que ya no valen. Además, durante la sesión se espera que el lector esté leyendo.
- **Alternativas descartadas:** bloquear solo el libro de la sesión (más permisivo, pero deja casos raros); deshabilitar los botones sin explicación (confunde).
- **Consecuencias:** la regla vive en la capa de interfaz, en `ControladorUI.puede_modificar_biblioteca()`, porque el estado de la sesión en curso no pertenece al dominio ni a la persistencia.

## D-014 · Modo lectura: la app no distrae durante una sesión

- **Fecha:** diciembre 2026 · **Sprint:** 1.1 (decisión diferida)
- **Decisión:** con una sesión activa, incluida la pausa, se desactivan todos los controles salvo los de la sesión (pausa/reanudar y fin de sesión): no se pueden agregar libros ni navegar. Se implementa cuando las funciones de la fase 1 estén completas.
- **Por qué:** coherente con el propósito de fomentar el hábito. La pausa es una interrupción momentánea, no un permiso para usar la app; no debe convertirse en un distractor de la lectura en curso.
- **Consecuencias:** el bloqueo se centraliza en `ControladorUI._actualizar_barra()`; `puede_modificar_biblioteca()` se mantiene como segunda barrera. Hay que decidir qué pasa con el aviso de "cambiar de libro" y el cierre de sesión de usuario, que hoy ya se bloquean con sesión activa.

## D-015 · Notas de sesión: texto privado, una por sesión

- **Fecha:** diciembre 2026 · **Sprint:** 1.2
- **Decisión:** al cerrar una sesión el lector puede dejar una nota de texto plano (hasta 2000 caracteres), una por sesión. En esta fase son siempre privadas y no hay columna de visibilidad; llegará en la fase 3 con valor por defecto `PRIVADA`.
- **Por qué:** respeta "todo lo compartible nace privado" sin diseñar antes de tiempo la granularidad de lo compartido, que sigue abierta en el brief.
- **Alternativas descartadas:** columna `visibilidad` desde ya (un solo valor posible); varias notas por sesión (más interfaz sin necesidad); texto con formato.
- **Consecuencias:** al llegar los grupos habrá una migración que agrega la columna, y su política RLS. El límite de 2000 caracteres vive en el dominio (`MAX_CARACTERES_NOTA`); la base solo rechaza el texto vacío. En la interfaz las notas se muestran plegadas para acortar el desplazamiento.

## D-016 · `PosicionDeLectura` y vectores de prueba compartidos

- **Fecha:** diciembre 2026 · **Sprint:** 1.2
- **Decisión:** la posición de lectura es un objeto de valor (valor, unidad, total conocido), sin redondeo, con unidades `PAGINA` y `PORCENTAJE`. Sus reglas se fijan en `contrato/vectores/posicion_de_lectura.json`, que `pytest` recorre y que la versión Android deberá cumplir.
- **Por qué:** D-009 exige un contrato compartido; el redondeo y la validación son justo donde dos lenguajes suelen diferir.
- **Alternativas descartadas:** casos escritos solo en `pytest` (habría que traducirlos a Dart); vectores dentro de `app/tests/fixtures/` (Flutter dependería de la carpeta de Python).
- **Consecuencias:** cualquier cambio de regla empieza por el archivo de vectores. `12.0` es una página válida y `12.5` no. `Libro.calcular_porcentaje_avance` sigue redondeando a 2 decimales; ambos coinciden al redondear. Si Flutter vive en otro repositorio habrá que compartir `contrato/`.

## D-017 · Las notas siguen a su sesión

- **Fecha:** diciembre 2026 · **Sprint:** 1.2
- **Decisión:** la nota guarda `sesion_id` y no copia la posición. Si se descarta la sesión o se borra el libro, la nota deja de verse (la fila se conserva). Borrar una nota es borrado lógico y `guardar_nota` no la revive: devuelve `False`.
- **Por qué:** una sola fuente de verdad y el mismo criterio de D-005.
- **Consecuencias:** al sincronizar (fase 2) habrá que definir si una nota "revive" junto con su sesión, igual que con los libros.