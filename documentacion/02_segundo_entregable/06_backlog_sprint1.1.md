# Backlog del Sprint 1.1 — Biblioteca completa

Proyecto: Leer Juntos · Fase 1 de la hoja de ruta (primer sprint) · Desarrollador único

## Sprint Goal

**El lector administra su biblioteca completa desde la interfaz: agrega libros buscándolos por título o autor (datos y portada desde Open Library, con ingreso manual siempre disponible), los edita y los borra, y descarta sesiones registradas por error. Las reglas de negocio viven en el dominio y todo sigue funcionando sin internet.**

## Decisiones que enmarcan el sprint

*(Las marcadas con ⚠ están por confirmar antes de empezar.)*

- ⚠ **Catálogo de libros: Open Library.** Es gratuita y no exige clave. Según su documentación (consultada en diciembre de 2026) limita a 1 solicitud por segundo si no te identificas y a 3 si envías un `User-Agent` con el nombre de la aplicación y un contacto.
  *Por qué no Google Books:* exige una clave de API en cada solicitud; una clave incrustada en una app de escritorio queda expuesta y su cuota se comparte entre todos los usuarios, lo que choca con la regla del brief de que los secretos no viven en el cliente. Si más adelante hace falta, puede usarse detrás de un servicio propio (Edge Function).
- ⚠ **Contacto para el `User-Agent`:** un correo del proyecto, no el personal (el archivo con ese texto se publica en el repositorio).
- **Sin dependencias nuevas.** Las llamadas HTTP usan `urllib` de la librería estándar, con tiempo de espera. El dominio no importa nada de red.
- **Puertos nuevos en el dominio:** `CatalogoLibros` (buscar datos de libros) y `AlmacenPortadas` (guardar y recuperar portadas). Sus adaptadores viven en una carpeta nueva, `app/src/externos/`, y `main.py` los compone.
- **La búsqueda solo ocurre por una acción del lector** (botón "Buscar"), nunca mientras escribe, y corre en segundo plano para no congelar la ventana.
- **Privacidad:** a internet solo sale el texto que el lector escribió en el buscador; ningún dato de cuenta ni de lectura.
- **Portadas:** se guarda la URL y se cachea la imagen en `app/data/portadas/` (ruta provisoria definida en `main.py`, como la de SQLite). No se sube nada a Supabase Storage (brief, sección 8).
- **La portada es opcional:** si no hay o falla la descarga, el libro se guarda igual.
- **Interfaz:** se reutilizan los componentes de `ui_comun`; sin rediseño general y sin lógica de negocio dentro de las vistas.
- **Esquema:** no hay migración nueva; las columnas `genero` y `portada_url` ya existen.
- **Con una sesión en curso no se modifica la biblioteca.** Mientras hay una sesión de lectura activa (cronómetro corriendo o en pausa) no se puede editar ni eliminar ningún libro ni descartar ninguna sesión, sea el activo u otro; la interfaz muestra un aviso y no abre el diálogo. La regla vive en `ControladorUI.puede_modificar_biblioteca()` y no en el dominio, porque la sesión en curso existe solo en el estado de la interfaz y no se guarda hasta finalizar. *Por qué:* cambiar el total de páginas o borrar el libro en ese momento dejaría la sesión apuntando a datos que ya no valen, y durante la sesión se espera que el lector esté leyendo.
- **La portada se puede cambiar pegando una URL.** El diálogo de edición tendrá un campo opcional "URL de la portada" (solo `https`), que se implementa en HU-1.7 junto con la caché. HU-1.2 ya cerró sin ese campo y conserva la `portada_url` existente. Dejarlo vacío quita la portada. *Por qué:* reutiliza la validación de `AlmacenPortadas`, no requiere selector de archivos y la URL sincroniza sin cambios en la fase 2. *Privacidad:* al guardar, la app solicita esa URL a un servidor elegido por el lector, que ve su dirección IP; no sale ningún dato de cuenta ni de lectura.
- ⚠ **El borrado de un libro no se puede deshacer desde la app.** Aunque el borrado es lógico (D-005), la v1 no tendrá papelera ni restauración, y el diálogo de confirmación lo advierte. *(Propuesta mía: confirma o ajusta.)*
## Estructura objetivo
```
app/
  data/
    portadas/                      # imágenes cacheadas (fuera de Git)
  src/
    dominio/
      models_datos_libro.py        # DatosLibro (objeto de valor)
      puertos/
        catalogo_libros.py
        almacen_portadas.py
    externos/
      __init__.py
      open_library.py              # adaptador del catálogo
      portadas_locales.py          # adaptador de portadas
    presentacion/
      v13_nuevo_libro.py           # + búsqueda
      v17_editar_libro.py          # nuevo diálogo
  tests/
    fixtures/
      open_library_*.json          # respuestas reales de ejemplo
    externos/
```

---

## Historias de usuario del sprint (en orden lógico)

### HU-1.1 · Correcciones heredadas del Sprint 0.1

**Como** desarrollador, **deseo** corregir los errores detectados al cerrar el Sprint 0.1 **para** empezar la fase 1 sobre una base sin fallas conocidas.

Criterios de aceptación:

- [ok ] Existe una prueba que reproduce el fallo de `ServicioMetricasPersonal.calcular_acumulado_anual` cuando la página final de una sesión es 0 (hoy `max()` recibe una secuencia vacía y las estadísticas personales se rompen), y con la corrección pasa.
- [ok ] `ControladorLectura.finalizar_y_guardar_sesion` rechaza (`ValueError`) una página inicial o final mayor al total del libro; hoy solo lo valida la interfaz. Los diálogos siguen mostrando su mensaje.
- [ok ] `ServicioAutenticacion` usa el nombre `repo_usuarios` para su atributo (hoy `repo_usuario`); una búsqueda en todo el proyecto no encuentra el nombre antiguo y `pytest` completo pasa.
- [ok ] `ServicioSesionManual.agregar_sesion` tiene anotaciones de tipo en todos sus parámetros.
- [ok ] `documentacion/` sin números repetidos (hoy dos archivos `04_...` en `02_segundo_entregable/`).
- [ok ] `arquitectura.md` corregido: `requirements*.txt`, `README.md`, `.env.example`, `.puml`, `test_esquema.py`, `test_sesion.py` (hoy falta) y `test_libro.py` (hoy aparece dos veces).
- [ok ] El estado de HU-0.12 en los documentos del sprint anterior refleja la prueba de humo en Linux como pendiente.
    -> La prueba pendiente de linux ha sido superda con éxito.
- [ok ] Todas las pruebas pasan (144 pruebas passed in 1.79s).

### HU-1.2 · Editar un libro desde la interfaz

**Como** lector, **deseo** corregir los datos de un libro de mi biblioteca **para** mantenerla al día sin tener que borrar y volver a crear el libro.

Criterios de aceptación:

- [ok] Cada libro de la biblioteca (vista 02) tiene un botón "Editar" (icono con la ayuda "Editar libro") que abre un diálogo con título, autor, género y total de páginas ya cargados.
- [ok ] Guardar usa `ControladorLectura.editar_libro`; la biblioteca, el libro activo del inicio y las estadísticas muestran el cambio sin reiniciar la app.
- [ok ] Si el nuevo total de páginas es menor a la página más avanzada leída, el diálogo muestra el mensaje de D-006 y no guarda.
- [ok ] Título y autor son obligatorios y el total debe ser un entero mayor a cero, con los mismos mensajes del diálogo "Nuevo libro".
- [ok ] Si se edita el libro activo, el inicio muestra los datos nuevos.
- [ ] El cambio persiste al cerrar y volver a abrir la app.
- [ok ] La vista no contiene reglas de negocio: solo llama al caso de uso y muestra el mensaje.
- [ok ] Mientras hay una sesión en curso (cronómetro corriendo o en pausa) no se puede editar ningún libro: se muestra un aviso y el diálogo no se abre.

### HU-1.3 · Borrar un libro desde la interfaz

**Como** lector, **deseo** quitar un libro de mi biblioteca **para** que mis estadísticas reflejen solo lo que realmente leo.

Criterios de aceptación:
- [ok ] Cada libro tiene un botón "Eliminar" (icono con la ayuda "Eliminar libro") que pide confirmación, indica cuántas sesiones dejarán de contar y advierte que no se puede deshacer desde la app.
- [ok ] Hay pruebas automáticas: las del caso de uso en `test_controlador_lectura.py` y una de flujo completo sobre SQLite que comprueba que el libro borrado no cuenta en las estadísticas ni reaparece al cerrar y reabrir la app. Recorrido manual completo.
- [ok ] Al confirmar se usa `borrar_libro`; el libro desaparece de la biblioteca, del selector de libros, de las estadísticas personales y de las de género.
- [ok ] Si era el libro activo, el inicio pasa al libro más recientemente leído o a "Aún no tienes libros".
- [ok ] No se puede borrar el libro mientras tiene una sesión en curso (cronómetro activo); se muestra un aviso.
- [ok ] Sus sesiones dejan de verse (D-005) pero siguen en la base.
- [ok ] Hay prueba automática del caso de uso y recorrido manual completo.
- [ok ] Mientras hay una sesión en curso (de cualquier libro) no se puede eliminar ningún libro: se muestra un aviso.
### HU-1.4 · Descartar una sesión desde la interfaz

**Como** lector, **deseo** descartar una sesión registrada por error **para** que mis estadísticas y proyecciones reflejen solo lo que realmente leí.

Criterios de aceptación:

- [ok ] En la tabla de sesiones de las estadísticas de **mis** libros cada fila tiene "Descartar", con confirmación que muestra fecha y páginas de la sesión.
- [ok ] Usa `descartar_sesion`; las estadísticas, el porcentaje de la biblioteca y la página sugerida al iniciar una sesión se actualizan.
- [ok ] El botón **no** aparece al ver el libro de otro miembro del grupo (vista 08): solo el dueño descarta.
- [ok ] No se puede descartar una sesión en curso (aún no guardada).
- [ok ] El cambio persiste al cerrar y volver a abrir la app.
- [ok ] Mientras hay una sesión en curso (de cualquier libro) no se puede descartar ninguna sesión: se muestra un aviso.
### HU-1.5 · Puerto de catálogo y adaptador de Open Library

**Como** desarrollador, **deseo** un puerto de catálogo de libros con un adaptador de Open Library **para** completar los datos de un libro desde una fuente externa sin acoplar el dominio a internet.

Criterios de aceptación:

- [ok ] **Primer paso (spike):** consulta real con tres libros (uno popular, uno en español, uno sin portada); las respuestas se guardan en `tests/fixtures/` y se anota qué campos vienen siempre y cuáles faltan (páginas, género, portada).
- [ok ] Existe `dominio/puertos/catalogo_libros.py` con `buscar(texto)`, que devuelve una lista de `DatosLibro` (vacía si no hay resultados) o lanza `CatalogoNoDisponible` si no hay conexión o el servicio falla. Tiene docstring con su contrato.

- [ok ] `DatosLibro` es un objeto de valor inmutable del dominio: título, autor, género (opcional; el adaptador de Open Library no lo completa, ver D-010), total de páginas (opcional), URL de portada (opcional) e identificador externo. No importa librerías de terceros.
- [ok ] `externos/open_library.py` usa `urllib` (sin dependencias nuevas), envía `User-Agent` con el nombre de la app y el contacto, tiene tiempo de espera, pide a lo más 10 resultados y solo los campos necesarios.
- [ok ] Hay a lo más una solicitud por acción del lector; respeta el límite de 1 por segundo.
- [ok ] Los campos faltantes en la respuesta no rompen nada: quedan vacíos o en `None`.
- [ok ] Sin red, tiempo agotado, respuesta con JSON inválido o código HTTP distinto de 200 producen `CatalogoNoDisponible` con un mensaje legible; ninguna excepción cruda llega a la interfaz.
- [ok ] Las pruebas no usan internet: el adaptador recibe por constructor la función que hace la solicitud y se prueba con los archivos de `tests/fixtures/`. Existe un catálogo en memoria para probar servicios e interfaz.
- [ok ] Una búsqueda de `import` en `dominio/` no muestra `urllib`, `http` ni `externos`.

### HU-1.6 · Agregar un libro buscándolo

**Como** lector, **deseo** buscar un libro por título o autor al agregarlo **para** no tener que escribir todos sus datos a mano.

Criterios de aceptación:

- [ok ] El diálogo "Nuevo libro" tiene un campo de búsqueda y un botón "Buscar"; **ingresar los datos a mano sigue disponible** sin usar la búsqueda.
- [ok ] La búsqueda solo ocurre por una acción del lector (botón "Buscar" o Enter en el campo), nunca mientras escribe.
- [ok ] Se muestran hasta 10 resultados con título, autor y total de páginas si lo hay.
- [ok ] Elegir un resultado precarga el formulario (título, autor, total de páginas y portada), todo editable antes de guardar; el género lo escribe el lector. Si falta el autor o el total de páginas, el formulario los pide.
- [ok ] Sin internet o con un error del servicio se muestra un mensaje claro ("No se pudo consultar el catálogo; puedes ingresar el libro a mano") y el formulario manual funciona.
- [ok ] Una búsqueda sin resultados lo informa.
- [ok ] A internet solo sale el texto escrito en el buscador.
- [ok ] La app arranca y todo lo demás funciona sin conexión.
- [ok ] Recorrido manual: con red, sin red, sin resultados y con un resultado sin total de páginas.



### HU-1.7 · Portadas con caché local

**Como** lector, **deseo** ver la portada de mis libros, también sin internet, **para** reconocerlos de un vistazo.

Criterios de aceptación:

- [ok ] Existe `dominio/puertos/almacen_portadas.py` con `guardar(id_libro, url)`, que devuelve la ruta local o `None` si falla, `obtener(id_libro)` y `quitar(id_libro)` (necesario para que cambiar o vaciar la URL no deje una imagen vieja).
- [ok ] `externos/portadas_locales.py` descarga solo por `https`, con tiempo de espera y tamaño máximo, comprueba que el contenido sea una imagen y la guarda en `app/data/portadas/`; la ruta se define en `main.py` y la carpeta está en `.gitignore`.
- [ok ] El nombre del archivo se deriva del `id_libro` y de una lista de extensiones permitidas (jpg, png, webp), nunca de la URL (evita escribir fuera de la carpeta).
- [ok ] Al guardar un libro con `portada_url` se intenta cachear en segundo plano; si falla, el libro se guarda igual.
- [ok ] La biblioteca, el selector de libros y las estadísticas del libro muestran la portada local si existe; si no, un marcador del mismo tamaño.
- [ok ] Sin internet, las portadas ya descargadas se siguen viendo.
- [ok ] El diálogo de edición (v17) tiene un campo "URL de la portada" (opcional, solo `https`). Si cambia al guardar, se intenta cachear la nueva imagen en segundo plano; si la descarga falla, el libro se guarda igual y se muestra el marcador. Dejarlo vacío quita la portada. A internet solo sale la solicitud a esa URL.
- [ok ] Una URL que no sea `https` se rechaza en el diálogo con un mensaje claro y no se guarda.
- [ok ] Al borrar un libro el archivo se conserva (el borrado es lógico); la limpieza de portadas huérfanas queda en el backlog.
- [ok ] Hay pruebas con una descarga falsa (sin internet).
- [ok ] Si la `portada_url` de un libro cambia al guardarlo, se vuelve a intentar la descarga. (El diálogo de edición de HU-1.2 no expone la portada; hoy el cambio solo puede venir de una búsqueda en el catálogo.)

- [ok ] La regla "portada vacía o https" vive en el dominio (`es_url_portada_valida`) y la aplican `registrar_libro` y `editar_libro`.

### HU-1.8 · Cierre del sprint

**Como** desarrollador, **deseo** cerrar el sprint con documentación y verificación **para** cumplir la definición de terminado del brief.

Criterios de aceptación:

- [ok ] `pytest` completo pasa con un solo comando y el recorrido manual completo funciona (cuenta, libro buscado y manual, editar, borrar, descartar sesión, cronómetro, sesión manual, estadísticas, cerrar y reabrir).
- [ok ] Prueba de humo en Linux Mint, incluida la pendiente del Sprint 0.1; si no hay disponibilidad, se registra de nuevo la excepción con fecha.
- [ok ] Registro de decisiones con: D-009 (versión Android con Dart y Flutter después de la v1), D-010 (Open Library como catálogo), D-011 (puertos `CatalogoLibros` y `AlmacenPortadas`, adaptadores en `externos/`), D-012 (portadas con caché local), D-013 (sin modificar libros con una sesión en curso) y D-014 (modo lectura, decisión diferida).
- [ok ] Brief actualizado: decisión abierta "API de libros" cerrada, y secciones 7 y 15 con la decisión sobre Android.
- [ok ] Diagrama de clases con los puertos y adaptadores nuevos.
- [ok ] Backlog actualizado con resultados; las ideas surgidas quedaron en el backlog o en "No ahora", no en el código.
- [ok ] Revisada la definición de terminado (sección 16 del brief) punto por punto.

---

## Decisiones por confirmar antes de empezar

1. ¿Open Library como catálogo? ---------> SI
2. ¿Qué correo de contacto del proyecto va en el `User-Agent`? --------> leerjuntos.app@gmail.com

## Fuera de este sprint

- Notas de sesión privadas y posición de lectura (Sprint 1.2).
- Proyecciones, metas y plazos; reemplazo del valor inventado de 0,5 págs/min (Sprint 1.3).
- Búsqueda por ISBN o lectura de código de barras.
- Miniaturas de portadas dentro de la lista de resultados de búsqueda.
- Limpieza de portadas huérfanas.
- Cuenta en la nube, sincronización, grupos, chat y recordatorios (fases 2 a 5).
- Cualquier trabajo de la versión Android.
- **Modo lectura (cuando las funciones de la fase 1 estén completas).** Mientras hay una sesión activa, leyendo o en pausa, se desactivan todos los demás botones de la app: no se pueden agregar libros ni navegar. Solo quedan los controles de la sesión (pausa/reanudar y fin de sesión). *Por qué:* la pausa es una interrupción momentánea y la app, que busca fomentar la lectura, no debe convertirse en una distracción durante la lectura en curso. Se implementa centralizando el bloqueo en `ControladorUI._actualizar_barra()`; `puede_modificar_biblioteca()` se mantiene como segunda barrera.
- **Restaurar libros borrados** (papelera): fuera de la v1.
- Cambiar la portada eligiendo otra desde el catálogo de Open Library (requiere miniaturas en los resultados de búsqueda).
- Subir una portada propia desde el dispositivo (no sincroniza sin Supabase Storage; reabriría una decisión del brief).

## Perspectiva de los dos sprints siguientes de la fase 1

- **Sprint 1.2 · Notas de sesión privadas.** Objeto de valor `PosicionDeLectura`, migración 002 (tabla de notas, privadas por defecto), notas de texto al cerrar una sesión y listado por libro. Primera oportunidad de dejar vectores de prueba compartidos con la futura versión Android.
- **Sprint 1.3 · Proyecciones y metas personales.** Plan de lectura (fecha objetivo y minutos al día), fecha estimada de término con la velocidad real, y manejo explícito de "sin datos suficientes".

## Borradores para el registro de decisiones

**D-009 · Versión Android con Dart y Flutter, después de la v1**
- **Decisión:** la versión Android se desarrollará con Dart y Flutter una vez terminada la v1 de Windows, reproduciendo el comportamiento de la versión Python con un contrato compartido (esquema SQL, reglas de dominio con vectores de prueba y sincronización con Supabase).
- **Por qué:** objetivo de aprendizaje y de portafolio; Flutter y Supabase tienen soporte oficial.
- **Alternativas consideradas:** empaquetar la misma app con Flet para Android (una sola base de código, a evaluar con una prueba previa).
- **Consecuencias:** dos bases de código; hay que mantener un contrato y vectores de prueba compartidos desde ahora.

**D-010 · Open Library como catálogo de libros**
- **Decisión:** el catálogo externo es Open Library, accedido con `urllib` e identificando la app con `User-Agent`.
- **Por qué:** gratuita, sin clave, compatible con la regla de no guardar secretos en el cliente.
- **Alternativas descartadas:** Google Books (clave en cada solicitud y cuota compartida).
- **Consecuencias:** Open Library no entrega un género fiable: su campo `subject` mezcla series, personajes, lugares e idiomas, y precargarlo ensuciaría las estadísticas por género. El género no se precarga y lo escribe el lector. Tampoco se pide `subject`, para enviar y recibir solo lo necesario.
**D-012 · portadas con caché local**
- **Consecuencias:** el lector puede cambiar la portada pegando una URL `https` en el diálogo de edición; la app solicita esa URL directamente, por lo que el servidor de destino ve la IP del lector.
- **Consecuencias:** el lector puede cambiar la portada pegando una URL `https` en el diálogo de edición; la app solicita esa URL directamente, por lo que el servidor de destino ve la IP del lector. Lo mismo ocurre con las portadas de Open Library (que redirige a archivo.org). Las descargas se hacen de a una, en segundo plano. No se envía el correo de contacto a servidores elegidos por el lector.

**D-013 · Sin editar ni eliminar libros, ni descartar sesiones, con una sesión en curso**
- **Decisión:** mientras hay una sesión activa (leyendo o en pausa) no se puede editar ni eliminar ningún libro, ni descartar ninguna sesión; la interfaz avisa y no abre el diálogo.
- **Por qué:** la sesión en curso no se guarda hasta finalizar; modificar el libro en ese momento la dejaría inconsistente. Además, el lector debería estar leyendo.
- **Alternativas descartadas:** bloquear solo el libro de la sesión (más permisivo, pero deja casos raros); deshabilitar los botones sin explicación (confunde).
- **Consecuencias:** la regla vive en la capa de interfaz (`ControladorUI`) porque el estado de la sesión en curso no pertenece al dominio ni a la persistencia.

**D-014 · Modo lectura: la app no distrae durante una sesión**
- **Decisión:** con una sesión activa, incluida la pausa, se desactivan todos los controles salvo los de la sesión. Se implementa al completar las funciones de la fase 1.
- **Por qué:** coherente con el principio de fomentar el hábito; la pausa es una interrupción momentánea, no un permiso para usar la app.
- **Consecuencias:** el bloqueo se centraliza en `_actualizar_barra()`; `puede_modificar_biblioteca()` queda como segunda barrera.

