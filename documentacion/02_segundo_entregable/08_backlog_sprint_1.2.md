# Backlog del Sprint 1.2 — Notas de sesión privadas

Proyecto: Leer Juntos · Fase 1 de la hoja de ruta (segundo sprint) · Desarrollador único

## Sprint Goal

**El lector puede dejar una nota de texto privada al cerrar una sesión (con cronómetro o manual), verla junto a la posición del libro a la que corresponde, editarla y borrarla. La posición de lectura queda modelada como objeto de valor, con vectores de prueba compartidos con la futura versión Android. Las reglas viven en el dominio y todo sigue funcionando sin internet.**

## Decisiones que enmarcan el sprint

*(Las marcadas con ⚠ están por confirmar antes de empezar.)*

- **Sin dependencias nuevas.**
- ⚠ **Las notas son siempre privadas en esta fase, y no hay columna de visibilidad todavía.** Hoy no existe ningún camino para que otro usuario lea una nota (los grupos llegan en la fase 3). La columna `visibilidad` se agregará entonces con una migración (`ADD COLUMN ... DEFAULT 'PRIVADA'`), así las notas ya guardadas siguen siendo privadas, como exige el principio rector. *Por qué:* la granularidad de lo compartido sigue siendo una decisión abierta del brief (sección 18) y una columna con un solo valor posible no aporta.
- ⚠ **Una nota opcional por sesión.** Es lo que describe el brief (sección 12: el audio será "un adjunto de la misma nota"). Si la sesión ya tiene nota, se edita; no se agrega otra.
- ⚠ **Texto plano de hasta 2000 caracteres**, constante del dominio (`MAX_CARACTERES_NOTA`) que la interfaz reutiliza como `max_length`. Una nota vacía o solo con espacios equivale a "sin nota".
- **La nota pertenece a la sesión.** Se guarda con `sesion_id` y no copia la posición: esta se calcula desde `pagina_fin` de la sesión y el total del libro. Así hay una sola fuente de verdad (las sesiones solo se agregan, brief sección 9).
- **Como en D-005**, las notas de una sesión descartada o de un libro borrado dejan de verse; borrar una nota es un borrado lógico (`deleted_at`) y guardar una nota borrada no la revive.
- **Puerto nuevo por agregado (D-002):** `RepositorioNotas` en `dominio/puertos/`, y un servicio nuevo, `ServicioNotasSesion`, que recibe solo ese puerto.
- ⚠ **`PosicionDeLectura` con dos unidades por ahora: `PAGINA` y `PORCENTAJE`.** `TIEMPO` queda para el audio, que está fuera de la v1. El objeto de valor no redondea: devuelve el porcentaje exacto y la interfaz lo formatea (el redondeo difiere entre lenguajes y sería una trampa para los vectores compartidos).
- ⚠ **Vectores de prueba compartidos en `contrato/vectores/`** en la raíz del repositorio, fuera de `app/`, porque los leerá también la futura versión Flutter (D-009). Son JSON que `pytest` recorre; un `LEEME.md` explica su formato.
- ⚠ **Editar y borrar notas no se bloquea con una sesión en curso.** D-013 protege la consistencia de la sesión que corre; una nota pertenece a una sesión ya guardada y no la toca. El modo lectura (D-014) lo bloqueará todo más adelante.
- **Privacidad:** ninguna nota sale del dispositivo en este sprint. La vista de otro miembro del grupo (vista 08) **nunca** muestra notas.
- **Interfaz:** se reutilizan los componentes de `ui_comun`; sin lógica de negocio dentro de las vistas.
- **Una sola migración:** `002_notas_sesion.sql`.

## Estructura objetivo

```
contrato/                              # compartido con la futura versión Android
  LEEME.md
  vectores/
    posicion_de_lectura.json
app/
  src/
    dominio/
      models_posicion.py               # PosicionDeLectura, UnidadPosicion
      models_nota.py                   # NotaSesion
      servicio_notas_sesion.py
      puertos/
        repositorio_notas.py
    persistencia/
      memoria/
        notas.py
      sqlite/
        migraciones/
          002_notas_sesion.sql
        notas.py
    presentacion/
      v20_editar_nota.py               # nuevo diálogo
      v21_eliminar_nota.py             # nuevo diálogo
  tests/
    dominio/
      test_posicion_de_lectura.py
      test_nota.py
      test_servicio_notas_sesion.py
    persistencia/
      test_contrato_notas.py
data_esquema/
  esquema_sqlite.sql                   # + notas_sesion
```

---

## Historias de usuario del sprint (en orden lógico)

### HU-1.9 · Correcciones heredadas del Sprint 1.1

**Como** desarrollador, **deseo** cerrar los pendientes menores del Sprint 1.1 **para** empezar las notas sobre una base ordenada.

Criterios de aceptación:

- [ ] `ControladorUI.puede_modificar_libros()` se renombra a `puede_modificar_biblioteca()` (ahora también cubre sesiones); una búsqueda en todo el proyecto no encuentra el nombre antiguo y `pytest` completo pasa. D-013 y D-014 del registro usan el nombre nuevo.
- [ ] El gráfico de `estadisticas.py` y `ui_comun` comparten una sola función para crear imágenes en base64 (con la compatibilidad Flet 1.x / anteriores); no queda código duplicado.
- [ ] `arquitectura.md` coincide con el árbol real del proyecto (sin nombres desfasados).
- [ ] Todas las pruebas pasan.

### HU-1.10 · `PosicionDeLectura` y vectores de prueba compartidos

**Como** desarrollador, **deseo** modelar la posición de lectura como objeto de valor, con casos de prueba en un archivo que pueda leer cualquier implementación **para** que la versión Android pueda reproducir exactamente la misma regla.

Criterios de aceptación:

- [ ] `dominio/models_posicion.py` define `UnidadPosicion` (`PAGINA`, `PORCENTAJE`) y `PosicionDeLectura(valor, unidad, total=None)`, inmutable y sin librerías de terceros. `total` es el total conocido de la edición (opcional).
- [ ] Rechaza (`ValueError`): valor negativo; una página no entera; un porcentaje mayor a 100; un total no positivo; una página mayor al total cuando este se conoce.
- [ ] `como_porcentaje()` devuelve el porcentaje exacto (sin redondear): `valor / total * 100` para páginas con total conocido, `None` si el total no se conoce, y el mismo valor para un porcentaje. Para las mismas páginas y total coincide con `Libro.calcular_porcentaje_avance`.
- [ ] Existe `contrato/vectores/posicion_de_lectura.json` con casos válidos e inválidos: página 0, página igual al total, página sobre el total, total desconocido, total cero, valor negativo, página decimal, porcentaje 37,5 y porcentaje 150.
- [ ] `tests/dominio/test_posicion_de_lectura.py` recorre ese archivo (los porcentajes se comparan con una tolerancia pequeña) y agrega los casos propios de Python (inmutabilidad).
- [ ] `contrato/LEEME.md` explica el formato de los vectores: campos de entrada, resultado esperado o error, y que son la especificación a cumplir.
- [ ] Una búsqueda de `import` en `dominio/` sigue sin mostrar librerías de red ni de interfaz (`test_arquitectura.py` pasa).

### HU-1.11 · Entidad `NotaSesion` y puerto `RepositorioNotas`

**Como** desarrollador, **deseo** una entidad de nota y un puerto de persistencia con su versión en memoria **para** probar las reglas sin base de datos.

Criterios de aceptación:

- [ ] `dominio/models_nota.py` define `NotaSesion(sesion_id, usuario_id, texto, id_nota=None)` con UUID generado por el cliente.
- [ ] El texto se limpia (espacios en los extremos) y se rechaza (`ValueError`, mensaje legible) si queda vacío o supera `MAX_CARACTERES_NOTA`. `cambiar_texto(texto)` aplica las mismas reglas.
- [ ] `dominio/puertos/repositorio_notas.py` declara: `guardar_nota`, `obtener_notas(libro_id)` y `borrar_nota`, cada uno con docstring de contrato.
- [ ] `guardar_nota` crea o actualiza la nota y devuelve `False` si la sesión ya tiene otra nota activa (como el apodo repetido de usuarios). Guardar una nota borrada no la revive.
- [ ] `obtener_notas(libro_id)` devuelve las notas activas de sesiones activas de libros activos, en orden de creación.
- [ ] `borrar_nota` es borrado lógico: devuelve `True` si borró, `False` si no existe o ya estaba borrada.
- [ ] `persistencia/memoria/notas.py` implementa el puerto (recibe el repositorio de sesiones para ocultar las notas de sesiones descartadas o de libros borrados) y devuelve copias.
- [ ] Una búsqueda de `import` en `dominio/` no muestra `persistencia`, `flet`, `supabase`, `sqlite3`, `urllib` ni `http`.

### HU-1.12 · Migración 002 y adaptador SQLite de notas

**Como** lector, **deseo** que mis notas queden guardadas en el dispositivo **para** conservarlas al cerrar la app.

Criterios de aceptación:

- [ ] `002_notas_sesion.sql` crea `notas_sesion`: `id_nota` (UUID `TEXT`, clave primaria), `sesion_id` y `usuario_id` (claves foráneas), `texto` (no vacío), `updated_at` y `deleted_at`. Hay un índice único parcial de `sesion_id` para notas activas (una nota activa por sesión) e índice por `usuario_id`.
- [ ] La base queda en la versión 2; aplicar las migraciones dos veces no produce errores. Las pruebas que comprueban la versión 1 se actualizan.
- [ ] `persistencia/sqlite/notas.py` implementa todo el puerto con consultas parametrizadas y una única función de mapeo fila → `NotaSesion`.
- [ ] `obtener_notas` junta la nota con su sesión y su libro, y oculta las de sesiones descartadas o libros borrados (las filas se conservan, D-005).
- [ ] `tests/persistencia/conftest.py` suma el repositorio de notas a la fixture `repos` (memoria y SQLite).
- [ ] `test_contrato_notas.py` corre contra memoria **y** SQLite: guardar y recuperar, una nota por sesión, copia al leer, solo las notas del libro pedido, borrado lógico, no revivir, y ocultar al descartar una sesión o borrar el libro.
- [ ] Pruebas propias de SQLite: `updated_at` cambia al actualizar, `deleted_at` queda marcado con la fila conservada, y una sesión inexistente produce error de integridad.
- [ ] `test_esquema.py` cubre la tabla nueva (clave primaria de texto, columnas de sincronización, claves foráneas).
- [ ] `data_esquema/esquema_sqlite.sql` refleja la migración 002.

### HU-1.13 · Servicio `ServicioNotasSesion`

**Como** lector, **deseo** que las reglas de mis notas estén en un solo lugar **para** que la interfaz solo las muestre.

Criterios de aceptación:

- [ ] `dominio/servicio_notas_sesion.py` recibe solo `RepositorioNotas`.
- [ ] `agregar_nota(sesion, texto)` devuelve la nota guardada. Rechaza (`ValueError` con mensaje legible): una sesión que no está guardada, un texto vacío o demasiado largo, y una sesión que ya tiene nota.
- [ ] `editar_nota(nota, texto)` aplica las mismas reglas de texto y devuelve `False` si la nota ya no existe.
- [ ] `borrar_nota(id_nota)` y `obtener_notas(libro_id)` delegan en el puerto.
- [ ] Las pruebas usan los repositorios en memoria e incluyen: texto con espacios sobrantes, exactamente en el máximo y un carácter por encima, sesión sin guardar y nota duplicada.
- [ ] Descartar una sesión con nota (`descartar_sesion`) oculta la nota sin cambiar `ControladorLectura`.

### HU-1.14 · Escribir una nota al cerrar una sesión

**Como** lector, **deseo** anotar lo que pienso al terminar de leer **para** no perder esa idea ni el punto del libro donde la tuve.

Criterios de aceptación:

- [ ] El diálogo "Última página de la sesión" y el de "Agregar sesión sin cronómetro" tienen un campo opcional "Nota de la sesión" (varias líneas, `max_length` tomado del dominio) con la leyenda "Solo tú puedes verla".
- [ ] Sin texto (o solo espacios) no se crea ninguna nota.
- [ ] La nota se valida **antes** de guardar la sesión: si no es válida, no se guarda nada y el diálogo muestra el mensaje.
- [ ] Con nota válida se guardan la sesión y la nota, y el aviso del inicio lo indica.
- [ ] Si la sesión se guardó pero la nota falla (error de la base), la sesión se conserva y el aviso dice que la nota no se pudo guardar.
- [ ] Cancelar no guarda nada, como hoy.
- [ ] `ControladorUI` recibe `ServicioNotasSesion` y `main.py` lo compone; las vistas no contienen reglas de negocio.
- [ ] La nota persiste al cerrar y volver a abrir la app.

### HU-1.15 · Ver, editar y borrar las notas de un libro

**Como** lector, **deseo** releer mis notas de un libro, corregirlas o quitarlas **para** mantener mis apuntes al día.

Criterios de aceptación:

- [ ] En las estadísticas de **mis** libros (vista 03) hay una tarjeta "Notas" con cada nota: fecha de la sesión, la posición ("Pág. 120 de 400 · 30 %", usando `PosicionDeLectura`) y el texto, ordenadas por la fecha de su sesión (la más antigua primero). Sin notas, la tarjeta lo dice.
- [ ] Cada nota tiene "Editar" (diálogo `v20_editar_nota`) y "Borrar" (diálogo `v21_eliminar_nota` con confirmación que advierte que no se puede deshacer desde la app). Editar rechaza un texto vacío con un mensaje que sugiere usar "Borrar".
- [ ] Las notas **no** aparecen al ver el libro de otro miembro del grupo (vista 08).
- [ ] Descartar una sesión con nota o borrar un libro con notas las oculta; el diálogo de descartar menciona que su nota también dejará de verse.
- [ ] Editar o borrar una nota **no** se bloquea con una sesión en curso, pero el aviso de D-013 sigue vigente para libros y sesiones.
- [ ] Los cambios persisten al cerrar y volver a abrir la app.
- [ ] Recorrido manual: nota con cronómetro y manual, editar, borrar, descartar la sesión con nota, borrar el libro, y ver el libro de un miembro sin notas.
----------------
- Anotación al llegar a esta historia de usuario: Se corre el riesgo a que el scroll de las notas sean muy largo, por tanto propongo que: El texto de las la notas sean deplegables (acordeon o algo similar)(no es una politica de spoilers en el sentido que no tiene como fin algún gesto de "seguridad" como advertencia visual, ventana emergente u similar. Solo es una tecnica para hacer más amigable el scroll). 
- Qué exista una cuador de busqueda, para ingresar un texto que se busque en todas las notas existentes de ese libro. 
- Averiguar con la IA lo siguiente: Aunque no se implementen en este momente, entender que coste de esfuerzo y de recursos significaria agregar: Corrector ortografico en las notas, posibilidad de agregar Negritas y Cursivas. Posibilidad de: al guardar un texto como "cita textual" tenga un formato distinro (ej: centrado, con alguna otra tipografia). Estas ideas no se implementarán ahora, pero quiero entender si es un esfuerzo aceptable para una futur versión, al menos para considerarlo.

### HU-1.16 · Cierre del sprint

**Como** desarrollador, **deseo** cerrar el sprint con documentación y verificación **para** cumplir la definición de terminado del brief.

Criterios de aceptación:

- [ ] `pytest` completo pasa con un solo comando y el recorrido manual completo funciona (cuenta, libro buscado y manual, editar, borrar, descartar sesión, sesión con cronómetro y manual con nota, ver/editar/borrar notas, estadísticas, cerrar y reabrir).
- [ ] Prueba de humo en Linux Mint, incluida la lectura de los vectores del contrato; si no hay disponibilidad, se registra de nuevo la excepción con fecha.
- [ ] Registro de decisiones con: D-015 (notas privadas de texto, una por sesión, sin visibilidad hasta la fase 3), D-016 (`PosicionDeLectura` y vectores de prueba compartidos en `contrato/`) y D-017 (las notas siguen a su sesión: se ocultan al descartarla o borrar el libro).
- [ ] Brief actualizado: la sección 12 indica que en la fase 1 las notas se guardan solo como privadas y que la visibilidad se agrega en la fase 3.
- [ ] Diagrama de clases con `PosicionDeLectura`, `NotaSesion`, `RepositorioNotas`, sus adaptadores y `ServicioNotasSesion`.
- [ ] `arquitectura.md` y `data_esquema/` actualizados.
- [ ] Backlog actualizado con resultados; las ideas surgidas quedaron en el backlog o en "No ahora", no en el código.
- [ ] Revisada la definición de terminado (sección 16 del brief) punto por punto.

---

## Decisiones por confirmar antes de empezar

1. ¿Una nota opcional por sesión (y no varias)? ---------> Respuesta: SÍ
2. ¿Notas siempre privadas en esta fase, sin columna de visibilidad hasta la fase 3? ---------> Respuesta: SÍ
3. ¿Máximo de 2000 caracteres por nota? ---------> Respuesta: 2000
4. ¿Vectores compartidos en `contrato/vectores/`, en la raíz del repositorio? ---------> Respuesta: Es algo que no conozco, pedir más informaicón para entender las implicancias de la desición.
5. ¿Editar y borrar notas sin bloqueo por sesión en curso? ---------> Respuesta: SÍ
6. ¿`PosicionDeLectura` sin redondeo y solo con `PAGINA` y `PORCENTAJE`? ---------> Respuesta: SÍ

## Fuera de este sprint

- Notas públicas, columna de visibilidad, política de spoilers (plegado de notas) y notificaciones sin contenido (fase 3).
- Unidad `TIEMPO` y todo lo que sea audio (fuera de la v1).
- Agregar una nota a una sesión ya cerrada: la tabla de sesiones no tiene espacio para otra columna en 440 px; se evaluará con el rediseño de las estadísticas.
- Varias notas por sesión, búsqueda dentro de las notas y exportarlas.
- Proyecciones, metas y plazos (Sprint 1.3).
- Modo lectura (D-014), al completar las funciones de la fase 1.
- Cuenta en la nube y sincronización de las notas (fase 2).

## Perspectiva del sprint siguiente de la fase 1

- **Sprint 1.3 · Proyecciones y metas personales.** Plan de lectura (fecha objetivo y minutos al día), fecha estimada de término con la velocidad real, y manejo explícito de "sin datos suficientes" (reemplaza el 0,5 págs/min inventado). Al cerrarlo se implementa el modo lectura.

## Borradores para el registro de decisiones

**D-015 · Notas de sesión: texto privado, una por sesión**
- **Decisión:** al cerrar una sesión el lector puede dejar una nota de texto (hasta 2000 caracteres), una por sesión. En esta fase son siempre privadas y no hay columna de visibilidad; llegará en la fase 3 con valor por defecto `PRIVADA`.
- **Por qué:** respeta "todo lo compartible nace privado" sin diseñar antes de tiempo la granularidad de lo compartido, que sigue abierta en el brief.
- **Alternativas descartadas:** columna `visibilidad` desde ya (un solo valor posible, sin uso); varias notas por sesión (más interfaz sin necesidad).
- **Consecuencias:** al llegar los grupos habrá una migración que agrega la columna y la política RLS correspondiente.

**D-016 · `PosicionDeLectura` y vectores de prueba compartidos**
- **Decisión:** la posición de lectura es un objeto de valor (valor, unidad, total conocido), sin redondeo, con unidades `PAGINA` y `PORCENTAJE`. Sus reglas se fijan en `contrato/vectores/posicion_de_lectura.json`, que `pytest` recorre y que la versión Android deberá cumplir.
- **Por qué:** D-009 exige un contrato compartido; el redondeo y la validación son justo donde dos lenguajes suelen diferir.
- **Consecuencias:** el formato de los vectores queda documentado en `contrato/LEEME.md`; cualquier cambio de regla empieza por el archivo.

**D-017 · Las notas siguen a su sesión**
- **Decisión:** la nota guarda `sesion_id` y no copia la posición. Si se descarta la sesión o se borra el libro, la nota deja de verse (la fila se conserva). Borrar una nota es borrado lógico.
- **Por qué:** una sola fuente de verdad y el mismo criterio de D-005.
- **Consecuencias:** al sincronizar (fase 2) habrá que definir si una nota "revive" junto con su sesión, igual que con los libros.