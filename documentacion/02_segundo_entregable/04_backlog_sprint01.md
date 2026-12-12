# Backlog del Sprint 0.1 — Refactorización y base de persistencia

Proyecto: Leer Juntos (repositorio TimeTurner) · Fase 0 de la hoja de ruta · Desarrollador único

## Sprint Goal

**Dejar la app funcionando sobre SQLite local, con el dominio desacoplado de la infraestructura, la persistencia dividida por agregado y pruebas automáticas del dominio que pasan, sin cambiar lo que el lector ve en la interfaz.**

## Decisiones que enmarcan el sprint

- **Sin ORM.** Se usa `sqlite3` de la librería estándar con consultas parametrizadas (`?`). El esquema se versiona con `PRAGMA user_version` y migraciones numeradas en SQL.
- **Ruta del archivo SQLite (provisoria).** `app/data/sqlite/leerjuntos.db`, en su propia carpeta y al mismo nivel donde vivían los JSON (`app/data/`). La ruta se define en un solo lugar, `main.py`, y se inyecta al adaptador. Al final del proyecto se reemplaza por la ruta del sistema en Windows (por ejemplo con `platformdirs`) sin tocar el resto del código.
- **Puertos por agregado, dentro del dominio.** Los puertos pertenecen a la capa de dominio; la persistencia los implementa, no al revés.
- **Alcance de SQLite en este sprint:** libros, sesiones y usuarios. Grupos y mensajes siguen en el repositorio JSON actual hasta la fase 3 y 4; se componen en `main.py`.
- **Datos de prueba actuales.** Los JSON de `app/data/` quedan como referencia y no se migran; la base SQLite nace vacía.
- **Interfaz sin cambios.** Las operaciones nuevas (editar y borrar libro, borrar sesión) quedan disponibles en dominio y persistencia; sus botones en la interfaz se agregan en la fase 1.

## Estructura objetivo

```
app/
  data/
    sqlite/
      leerjuntos.db          # generado al arrancar (fuera de Git)
  src/
    dominio/
      puertos/
        repositorio_libros.py
        repositorio_sesiones.py
        repositorio_usuarios.py
        repositorio_grupos.py
        repositorio_mensajes.py
    persistencia/
      sqlite/
        conexion.py          # conexión + migraciones
        migraciones/
        libros.py
        sesiones.py
        usuarios.py
      memoria/               # repositorios en memoria para pruebas
      repo_json.py           # se mantiene para grupos y mensajes
  tests/
    dominio/
    persistencia/
```

---

## Historias de usuario del sprint (en orden lógico)

### HU-0.1 · Puertos de persistencia por agregado

**Como** desarrollador, **deseo** dividir `IRepositorioDatos` en puertos pequeños por agregado (libros, sesiones, usuarios, grupos, mensajes) **para** que cada caso de uso dependa solo de lo que usa y sea fácil de probar y de reemplazar.

Criterios de aceptación:

- [ok ] Existe un archivo de puerto por agregado dentro de `dominio/puertos/`.
- [ok] Cada puerto contiene solo los métodos de su agregado.
- [ok ] Libros declara: guardar, obtener por usuario, obtener por id, editar y borrar (borrado lógico).
- [ok ] Sesiones declara: registrar, obtener por libro, obtener por usuario y borrar (borrado lógico). No declara "editar", porque las sesiones solo se agregan.
- [ok ] Usuarios declara: guardar, obtener por apodo y obtener por id.
- [ok ] Grupos y mensajes conservan los métodos que hoy existen, sin ampliarlos.
- [ok ] Cada método tiene docstring con su contrato (qué recibe, qué devuelve y qué pasa si no existe).
- [ok ] `IRepositorioDatos` deja de existir o queda solo como alias temporal marcado como obsoleto.

### HU-0.2 · Dominio sin dependencias de infraestructura

**Como** desarrollador, **deseo** que ningún archivo de `dominio/` importe de `persistencia/`, de Flet ni de librerías de terceros **para** cumplir la arquitectura hexagonal y poder cambiar de almacenamiento sin tocar el dominio.

Criterios de aceptación:

- [ok ] `controlador_lectura.py`, `servicio_autenticacion.py`, `servicio_gestor_grupo.py` y `servisio_sesion_manual.py` importan los puertos desde `dominio/puertos/`, no desde `persistencia.repositorio`.
- [ok ] Cada servicio recibe solo los puertos que necesita (no el repositorio completo).
- [ok ] Una búsqueda de `import` en `dominio/` no muestra `persistencia`, `flet`, `supabase` ni `sqlite3`.
- [ok ] Las anotaciones de tipo de `SesionLectura` son correctas (`inicio_utc`, `fin_utc` y `_inicio_pausa_temp` como `datetime | None`; `pagina_fin` como `int | None`).
- [ok ] El archivo `servisio_sesion_manual.py` se renombra a `servicio_sesion_manual.py` y se corrige su importación en la vista 16.
- [ok ] Los archivos antiguos `servicio.py` y `cliente.py` (consola del Sprint 1) quedan fuera de la estructura activa o se eliminan, sin dejar importaciones rotas.
- [ok ] La app arranca con los repositorios JSON actuales y se comporta igual que antes.

### HU-0.3 · Repositorios en memoria para pruebas

**Como** desarrollador, **deseo** una implementación en memoria de los puertos de libros, sesiones y usuarios **para** probar la lógica del dominio sin archivos, sin base de datos y sin red.

Criterios de aceptación:

- [ok ] Existe un repositorio en memoria por cada puerto de libros, sesiones y usuarios, dentro de `persistencia/memoria/`.
- [ok ] Cada uno implementa todos los métodos de su puerto.
- [ok ] El borrado lógico oculta el registro de las consultas, pero el registro sigue existiendo internamente.
- [ok ] No usan disco ni red.
- [ok ] Se pueden crear con datos iniciales en una línea dentro de una prueba.

### HU-0.4 · Pruebas automáticas del dominio

**Como** desarrollador, **deseo** pruebas automáticas de las entidades y los servicios del dominio **para** refactorizar con la seguridad de saber que nada se rompió.

*(Cuando llegue este punto, te guío paso a paso: instalar pytest, estructura de carpetas, escribir la primera prueba, ejecutarla e interpretar el resultado.)*

Criterios de aceptación:

- [ok ] `pytest` está instalado y declarado en el archivo de dependencias de desarrollo.
- [ok ] Existe la carpeta `tests/dominio/` y `pytest` la descubre sin configuración extra.
- [ok ] `Libro`: rechaza total de páginas ≤ 0 y calcula bien el porcentaje en 0, en un valor intermedio, en el total y por encima del total.
- [ok ] `SesionLectura`: valida página final menor a la inicial, descuenta pausas y calcula páginas leídas y velocidad (PPM).
- [ok ] `SesionLectura`: se prueban las transiciones de estado (iniciar, pausar, reanudar, detener) y que detener estando en pausa cierra la pausa.
- [ok ] `CalculadorProyecciones`: casos sin sesiones, con sesiones, libro completado y velocidad cero.
- [ok ] `ServicioMetricasPersonal` y `ServicioMetricasGenero`: acumulado anual y agrupación por género, incluyendo libros sin género.
- [ok ] `ServicioSesionManual`: rechaza páginas y minutos inválidos y guarda una sesión válida (con repositorio en memoria).
- [ok ] `ServicioAutenticacion`: registro válido, apodo repetido, contraseña fuera de rango, correo inválido e ingreso con clave incorrecta.
- [ok ] Todas las pruebas pasan con un solo comando y ninguna depende del orden de ejecución.
- [ok ] Los casos que revelen errores reales quedan anotados en el backlog (no se corrigen dentro de esta historia si exceden el sprint).

### HU-0.5 · Conexión SQLite con ruta definida y migraciones

**Como** desarrollador, **deseo** un módulo de conexión que cree el archivo SQLite en `app/data/sqlite/` y aplique migraciones numeradas **para** tener una base local con esquema versionado y reemplazable de ruta.

Criterios de aceptación:

- [ok ] Existe `persistencia/sqlite/conexion.py` que recibe la ruta del archivo como parámetro.
- [ok ] `main.py` define la ruta `app/data/sqlite/leerjuntos.db` en un solo lugar y la inyecta.
- [ok ] Si la carpeta `app/data/sqlite/` no existe, se crea al arrancar.
- [ok ] Si el archivo no existe, se crea con el esquema completo; si existe, solo se aplican las migraciones pendientes.
- [ok ] La versión del esquema se guarda en `PRAGMA user_version` y las migraciones viven en archivos SQL numerados.
- [ok ] Aplicar las migraciones dos veces seguidas no produce errores ni duplica datos.
- [ok ] Se activan las claves foráneas (`PRAGMA foreign_keys = ON`) en cada conexión.
- [ok ] Todas las consultas usan parámetros `?`; no hay SQL armado con f-strings.
- [ok ] El archivo `.db` está en `.gitignore` (junto con `-wal` y `-shm`).
- [ok ] Cambiar la ruta solo exige modificar la línea de `main.py` (se comprueba apuntando a una ruta temporal).

--------
Hallazgos de HU-0.4:

CalculadorProyecciones: con velocidad cero usa un valor inventado de 0.5 págs/min y entrega una estimación que parece real.
estimar_tiempo_restante toma sesiones[0].pagina_inicio sin ordenar ni filtrar por estado.
--------
### HU-0.6 · Esquema inicial de libros, sesiones y usuarios

**Como** desarrollador, **deseo** definir las tablas iniciales con las columnas de sincronización ya incluidas **para** no migrar datos cuando llegue la sincronización con Supabase en la fase 2.

Criterios de aceptación:

- [ok ] Existen las tablas `usuarios`, `libros` y `sesiones_lectura` en la migración 001.
- [ok ] Los identificadores son UUID generados por el cliente, guardados como `TEXT` (clave primaria).
- [ok ] Cada tabla tiene `updated_at` y `deleted_at` (nulo mientras el registro esté activo).
- [ok ] `libros.usuario_id` y `sesiones_lectura.libro_id` / `usuario_id` son claves foráneas.
- [ok ] Las fechas se guardan en UTC en formato ISO 8601.
- [ok ] `usuarios.apodo` es único sin distinguir mayúsculas.
- [ok ] `sesiones_lectura` guarda página inicial, página final, inicio, fin, minutos de pausa y estado.
- [ok ] Hay índices por `usuario_id` en libros y por `libro_id` y `usuario_id` en sesiones.
- [ok ] El esquema queda reflejado en `dataEsquema/esquemaSQL.sql` (hoy vacío).

### HU-0.7 · Adaptador SQLite de libros

**Como** lector, **deseo** que mis libros se guarden en el dispositivo y que pueda corregirlos o quitarlos **para** mantener mi biblioteca al día sin depender de internet.

Criterios de aceptación:

- [ok ] `persistencia/sqlite/libros.py` implementa todo el puerto de libros.
- [ok ] Guardar un libro nuevo y consultarlo por id devuelve los mismos datos.
- [ok ] Guardar un libro existente lo actualiza y modifica `updated_at`.
- [ok ] Editar cambia título, autor, género, total de páginas y portada sin perder sus sesiones.
- [ok ] Borrar marca `deleted_at` y el libro deja de aparecer en la biblioteca y en las consultas por id.
- [ok ] Obtener libros devuelve solo los del usuario pedido y solo los no borrados.
- [ok ] El mapeo de fila a entidad `Libro` está en una única función del módulo.
- [ok ] Los casos de uso `editar_libro` y `borrar_libro` existen en `ControladorLectura` y usan el puerto.

### HU-0.8 · Adaptador SQLite de sesiones

**Como** lector, **deseo** que mis sesiones de lectura se guarden en el dispositivo y que pueda descartar una registrada por error **para** que mis estadísticas reflejen solo lo que realmente leí.

Criterios de aceptación:

- [ok ] `persistencia/sqlite/sesiones.py` implementa todo el puerto de sesiones.
- [ok ] Registrar una sesión y recuperarla por libro conserva página inicial y final, fechas en UTC, minutos de pausa y estado.
- [ok ] Obtener sesiones por usuario devuelve las de todos sus libros (sin recorrer libro por libro).
- [ok ] Borrar una sesión marca `deleted_at` y deja de contar en biblioteca, estadísticas y proyecciones.
- [ok ] No existe operación de editar una sesión (decisión de la sección 9 del brief).
- [ok ] Las sesiones recuperadas devuelven `datetime` con zona UTC, no texto.
- [ok ] Existe el caso de uso `descartar_sesion` en el dominio.

- Desisiones Tomadas -> Implementadas[ok]:
  -No se puede editar las páginas totales de un libro a un  número menor a las páginas lidas.
  -No se pueden guardar sesiones en un libro borrado.
  -El usuario no puede obtener las sesiones de un libro que ha borrado
  -El resto del grupo no puede seguir viendo las sesiones o información de un libro borrado de otro miembro del grupo
  
### HU-0.9 · Adaptador SQLite de usuarios

**Como** lector, **deseo** que mi cuenta quede guardada en el dispositivo **para** ingresar con mi apodo y contraseña aunque no haya internet.

Criterios de aceptación:

- [ok ] `persistencia/sqlite/usuarios.py` implementa todo el puerto de usuarios.
- [ok ] Guardar un usuario y buscarlo por apodo (sin distinguir mayúsculas) y por id devuelve los mismos datos.
- [ok ] La contraseña se guarda solo como hash, nunca en texto plano.
- [ok ] Intentar guardar un apodo repetido falla de forma controlada y el servicio de autenticación lo informa con su mensaje actual. El mismo Usuario puede cambiar su apodo ya que la verificación no incluye su propio ID ejemplo: Ana -> ANA
- [ok ] Buscar un usuario inexistente devuelve `None`, sin lanzar errores.

Advertencia Para recordar:
 -El hash actual es SHA-256 sin sal, que es rápido de calcular y vulnerable si alguien obtiene la base. Para la fase 2 el brief ya plantea Supabase Auth; cuando llegue el momento conviene reemplazar este esquema en lugar de endurecerlo.


### HU-0.10 · Pruebas de los adaptadores SQLite

**Como** desarrollador, **deseo** probar cada adaptador SQLite con una base en memoria **para** asegurar que cumple el mismo contrato que el repositorio en memoria.

*(Te guío paso a paso cuando lleguemos aquí, incluyendo cómo reutilizar un mismo conjunto de pruebas para ambos adaptadores.)*

Criterios de aceptación:

- [ok ] Existe `tests/persistencia/` con pruebas para libros, sesiones y usuarios.
- [ok ] Las pruebas usan `:memory:` o un archivo temporal que se borra al terminar; nunca tocan `app/data/`.
- [ok ] Las mismas pruebas de contrato se ejecutan contra el repositorio en memoria y contra SQLite, y ambos pasan.
- [ok ] Se prueba el borrado lógico: el registro no aparece en consultas, pero la fila sigue en la tabla.
- [ok ] Se prueba que las migraciones se pueden aplicar dos veces y que una base nueva queda en la versión esperada.
- [ok ] Se prueba que `updated_at` cambia al actualizar un registro.
- [ok ] Todas las pruebas del proyecto (dominio y persistencia) pasan con un solo comando.

### HU-0.11 · Composición en `main.py` con SQLite

**Como** lector, **deseo** abrir la app y seguir usándola igual que antes, ahora con mis datos en SQLite **para** tener una base sólida sobre la que crecen las funciones nuevas.

Criterios de aceptación:

- [ok ] `main.py` es el único lugar que conoce las implementaciones concretas (SQLite y JSON).
- [ok ] Libros, sesiones y usuarios usan los adaptadores SQLite; grupos y mensajes siguen con el repositorio JSON actual.
- [ok ] La app arranca sin variables de Supabase y sin conexión a internet.
- [ok ] Crear cuenta, ingresar, registrar un libro, medir una sesión con cronómetro y agregar una sesión manual funcionan de principio a fin.
- [ok ] Las estadísticas del libro y del usuario muestran los datos recién guardados en SQLite.
- [ok ] Cerrar y volver a abrir la app conserva cuentas, libros y sesiones.
- [ok ] Se crea el archivo `app/data/sqlite/leerjuntos.db` en el primer arranque.
- [ok ] El repositorio híbrido y `repo_supabase.py` no se usan en la composición actual, pero se conservan sin modificar para la fase 2.

### HU-0.12 · Cierre del sprint

**Como** desarrollador, **deseo** cerrar el sprint con la documentación y la verificación en Linux **para** cumplir la definición de terminado del brief.

Criterios de aceptación:

- [pendiente ] La app arranca y las pruebas pasan en Linux Mint (prueba de humo).
- [ok ] Los nombres de archivo usan un solo estilo de mayúsculas y minúsculas, y `dataEsquema/esquemaSQL.SQL` y `.sql` no están duplicados.
- [ok ] La dependencia de desarrollo (pytest) y las de ejecución están en archivos de dependencias separados.
- [ok ] Existe un registro de decisiones con tres entradas breves: sin ORM, puertos por agregado dentro del dominio y ruta provisoria del archivo SQLite.
- [ok ] `documentacion/04_diagrama_clases.puml` refleja los puertos nuevos.
- [ok ] `documentacion/01_backlog.md` está actualizado con este sprint y sus resultados.
- [ok ] Las ideas surgidas durante el sprint quedaron en el backlog o en "No ahora", no en el código.
- [ok ] Se revisó la lista de la definición de terminado (sección 16 del brief) punto por punto.

---

## Fuera de este sprint

- Botones de editar y borrar libro, y de descartar sesión, en la interfaz (fase 1).
- Notas de sesión con visibilidad privada o pública (fase 1).
- Migrar los datos de prueba de los JSON a SQLite.
- SQLite para grupos y mensajes, cuenta en la nube y sincronización con Supabase (fases 2 a 4).
- Ruta definitiva del archivo SQLite en Windows (cierre del proyecto).
