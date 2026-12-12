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