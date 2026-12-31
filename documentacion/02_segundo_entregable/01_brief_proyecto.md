# Brief del proyecto: Leer Juntos

*Cliente y desarrollador: el mismo. Versión 1.0 del brief · diciembre de 2026 · Nombre del proyecto: Leer Juntos (TimeTurner es el nombre histórico del repositorio)*

## 1. Resumen

Leer Juntos es una aplicación social de fomento lector. Leer es un acto personal, pero el hábito se construye mejor en comunidad. La app permite crear **grupos de lectura transparentes** (una familia, una pareja, un grupo de amigos, un club) donde los integrantes comparten qué leen, cómo avanzan y las ganas de seguir leyendo.

No es una app deportiva de la lectura. Hay estadísticas, proyecciones y, en su momento, rankings, pero todos están al servicio del hábito y nunca al revés. Un hábito no se construye al ojo, se construye con datos reales y con compañía.

## 2. Principio rector

> **Los datos son privados por defecto dentro del grupo transparente, se comparten como acompañamiento, nunca como comparación.**

Este principio decide los casos dudosos. Ante cualquier funcionalidad nueva se pregunta: ¿esto ayuda a que alguien siga leyendo, o lo presiona a competir? Si presiona, se rediseña o se descarta.

Consecuencias concretas:

- Los datos de lectura se comparten solo dentro de un grupo y solo con quienes el usuario aceptó como parte de él.
- Todo lo que se puede compartir es privado por defecto: solo el usuario decide, manualmente, qué comparte y con quién, y puede volver a hacer privado en cualquier momento lo que había hecho público.
- Las estadísticas y los rankings, cuando existan, serán opcionales y activables por el grupo, no una condición para usar la app.
- Los mensajes de ánimo, las notas y los resúmenes del día respetan la política de spoilers (sección 12).

## 3. Contexto y objetivo

**Origen.** Leer Juntos nació como proyecto académico de primer año y obtuvo la nota máxima, cumpliendo lo comprometido al presentarlo. Funciona como prototipo, pero está lejos de ser un producto terminado.

**Objetivo del proyecto.** Convertirlo en un producto profesional, funcional y usable, que pueda mostrarse con orgullo en un portafolio. No busca ganancias económicas; busca experiencia y prestigio profesional demostrando habilidades con algo real.

**Criterio de éxito.** Una versión 1.0 instalable en Windows, estable, con documentación y código que se pueda mostrar a un reclutador.

## 4. Público objetivo

La versión 1 **no contempla menores de edad** (ver sección 11). Los públicos son:

- **Familias y hogares de adultos o adolescentes con vínculo voluntario**, que quieren fomentar la lectura con el ejemplo y el acompañamiento, no como meta escolar sino como un hábito fundamental para la vida adulta.
- **Clubes de lectura:** grupos que acuerdan llegar a cierta fecha con una lectura y se dan ánimo día a día, no solo en la reunión semanal o mensual.
- **Lectores individuales:** personas que se ponen metas propias y calculan cuándo terminarán un libro según su ritmo y su tiempo disponible.

Un grupo es un concepto genérico: puede tener dos personas o veinte. La app no distingue "tipos" de grupo en la v1.

## 5. Alcance de la versión 1

### Dentro del alcance

1. Registro de libros, con datos completados desde Open Library (título, autor, total de páginas y portada; el género lo escribe el lector).
2. Sesiones de lectura con notas de texto (privadas o públicas, con posición de lectura) y medición del ritmo personal.
3. Proyecciones y planificación personal (fecha estimada de término, metas y plazos).
4. Guardado local en SQLite.
5. Cuenta de usuario y sincronización con Supabase, para usar la misma cuenta en varios dispositivos.
6. Grupos de lectura con ingreso por código temporal y progreso compartido.
7. Chat de grupo en tiempo real, con texto ocultable como spoiler.
8. Recordatorios configurables.

### Fuera del alcance de la v1 (ver también sección 15)

- Aplicación Android y cualquier otra plataforma.
- Cuentas y funcionalidades pensadas para menores.
- Todo lo que sea audio (notas de voz, grabaciones, transcripción), por el espacio de almacenamiento que exige, y los resúmenes con IA.
- Notificaciones push remotas (FCM).
- Monetización.

## 6. Hoja de ruta por funcionalidades

Se trabaja por funcionalidades completas, de principio a fin; no se pasa a la siguiente hasta terminar la actual. El orden propuesto sigue la dependencia técnica y el valor para el usuario:

| Fase | Funcionalidad | Resultado esperado |
| --- | --- | --- |
| 0 | Refactorización y base | Dominio desacoplado, persistencia local en SQLite, estructura de proyecto y pruebas del dominio |
| 1 | Libros, sesiones de lectura con notas de texto privadas y proyecciones personales | App útil por sí sola, sin internet ni cuenta |
| 2 | Cuenta y sincronización | Mismos datos en más de un dispositivo, con RLS desde el primer día |
| 3 | Grupos, ingreso por código temporal, progreso compartido y notas públicas | Un grupo puede ver el avance de sus miembros según lo que cada uno comparte |
| 4 | Chat en tiempo real | Mensajes por grupo con Supabase Realtime y opción de ocultar spoilers |
| 5 | Recordatorios | Notificaciones locales configurables en Windows |
| 6 | Empaquetado e instalador | Versión 1.0 distribuible en Windows |
| Después | Notificaciones remotas (FCM + Edge Functions), audio (notas de voz) y resúmenes con IA, otras plataformas | A decidir tras la v1 |

Cada fase se divide en sprints con un objetivo claro (ver sección 10).

## 7. Plataformas

**Prioridad actual: Windows.** Es donde el desarrollador domina las herramientas (Python, SQL y Flet) y donde se puede avanzar con certeza.

**Android y otras plataformas** (macOS, web) quedan **diferidas** hasta después de la v1. Para Android se decidió una versión con Dart y Flutter (D-009), que reproducirá el comportamiento de la versión Python mediante un contrato compartido: esquema SQL, reglas de dominio con vectores de prueba y sincronización con Supabase. Hasta terminar la v1 de Windows no se invierte en ello, salvo mantener ese contrato.

Lo único que se exige hoy a la arquitectura es no cerrar puertas: lo que dependa de la plataforma (rutas de archivos, notificaciones, almacenamiento de secretos, audio) vive detrás de interfaces propias, de modo que cambiar de plataforma sea reemplazar un adaptador y no reescribir el dominio.

**Linux.** El desarrollador tendrá Windows y Linux Mint en el mismo equipo. Windows sigue siendo la plataforma objetivo de la v1, pero Linux se usa como segundo entorno de prueba: antes de cerrar cada fase se verifica que la app arranca y funciona allí (prueba de humo). El empaquetado y la distribución para Linux se evalúan después de la v1. Para no atar el código a un sistema: un entorno virtual por sistema con las dependencias en un archivo, rutas de datos con una librería como `platformdirs`, un solo estilo de mayúsculas y minúsculas en los nombres de archivo, y saltos de línea gestionados con `.gitattributes`.

**Distribución.** Las cuentas en las tiendas las gestiona el desarrollador. El empaquetado y la publicación en tiendas de Windows se verifican en la fase 6 (requisitos y formatos vigentes a esa fecha).

## 8. Stack y arquitectura

**Tecnologías:** Python, Flet (interfaz), SQLite (local), Supabase (Postgres, autenticación, Realtime y, más adelante, Storage y Edge Functions),Open Library como catálogo externo de libros (D-010).

**Arquitectura:** hexagonal y evolutiva.

- **Dominio:** capa pura, sin dependencias de librerías de terceros. Contiene entidades con comportamiento (no anémicas), objetos de valor, agregados, eventos de dominio y servicios de dominio.
- **Aplicación:** casos de uso que orquestan el dominio.
- **Infraestructura (capa exterior):** adaptadores para SQLite, Supabase, APIs de libros, notificaciones y la interfaz Flet.
- **Composición:** la inyección de dependencias ocurre en `main.py`, que es el único lugar que conoce las implementaciones concretas.

**Regla de oro:** hacer lo que toca en el momento que toca. Los puertos, los objetos de valor y los agregados se crean cuando una funcionalidad los necesita, no antes. El código se mantiene desacoplado, pero no se anticipan problemas que todavía no existen.

**Lenguaje ubicuo:** los nombres del código reflejan el vocabulario del dominio (libro, lectura, sesión de lectura, grupo, plan de lectura, miembro). Se define un glosario y se respeta en código, documentos y conversaciones con la IA.

**Imágenes de portada:** se guarda la URL que entrega la API de libros y se cachea la imagen en una carpeta local ligada a SQLite. No se suben portadas a Supabase Storage salvo que una necesidad concreta lo pida.

## 9. Datos y sincronización

La sincronización es la parte técnicamente más difícil del proyecto. Se decide el diseño **antes** de escribir código de la fase 2. Decisiones tomadas:

1. **Identificadores generados en el cliente (UUID).** Permiten crear datos sin conexión sin colisiones.
2. **`updated_at` y borrado lógico** en las tablas sincronizables, para detectar cambios y propagar eliminaciones.
3. **Regla de conflictos simple:** gana la última escritura, a nivel de campo cuando sea posible.
4. **Progreso como sesiones de lectura que solo se agregan.** Cada sesión (fecha, posición de inicio y de fin, duración) es un registro nuevo y no se edita el "estado actual" sobre sí mismo. El avance de un libro se calcula a partir de sus sesiones. Esto casi elimina los conflictos y entrega los datos duros para las proyecciones.

El repositorio híbrido actual (JSON + Supabase) es una buena base conceptual; en la fase 0 se reemplaza el almacenamiento JSON por SQLite detrás del mismo puerto.

## 10. Metodología de trabajo

Se toman fragmentos de varias metodologías. No se busca cumplirlas por completo, solo usar lo que sirve a este proyecto:

- **Funcionalidades (FDD):** el trabajo se organiza por funcionalidad completa, de extremo a extremo. Una funcionalidad a la vez.
- **Sprints (Scrum):** el *product backlog* prioriza las funcionalidades; cada sprint dura 1–2 semanas y tiene un *sprint goal* y criterios de aceptación por historia de usuario.
- **Documentación primero (DDD de documentación):** antes de construir se escribe lo necesario: este brief, el backlog con sprints y criterios de aceptación, y los diagramas que hagan falta (casos de uso y clases), de forma ligera y bajo demanda, no completos por adelantado.
- **Arquitectura evolutiva y XP:** diseño simple, refactorización continua, pruebas del dominio, integración frecuente.
- **DDD táctico y estratégico:** ver sección 8.
- **Decisiones registradas:** cada decisión de arquitectura importante se anota en un registro breve (qué se decidió, por qué, qué alternativas se descartaron).

**Límite de trabajo en curso: 1.** Una sola funcionalidad abierta a la vez. Las ideas nuevas se anotan en el backlog o en la lista "No ahora" y no entran al sprint en curso.

## 11. Privacidad, seguridad y menores

- **Menores de edad:** la v1 no los contempla ni se orienta a ellos. Se evaluará en una versión posterior, con su análisis legal (protección de datos, consentimiento, políticas de las tiendas para apps infantiles).
- **Seguridad en Supabase:** las políticas **Row Level Security (RLS) son de primer nivel y se diseñan con el modelo de datos**, no se agregan después. La regla base: una persona solo accede a sus propios datos y a los datos que los miembros de sus grupos decidieron compartir con ella.
- **Visibilidad por libro y por dato:** todo dato compartible nace privado y solo pasa a ser visible para otros por decisión explícita del usuario (ver sección 12).
- **Cuenta y datos:** la app ofrecerá eliminar la cuenta y los datos, requisito habitual de las tiendas y buena práctica de privacidad. Se redacta una política de privacidad antes de publicar.
- **Secretos:** las claves privadas (por ejemplo, las de FCM en el futuro) nunca viven en el cliente.

## 12. Compartir, grupos y spoilers

Estas reglas aplican el principio rector a las funcionalidades de grupos y notas.

### Todo es privado por defecto

- Todo lo que puede compartirse (progreso de un libro, sesiones, notas) nace privado.
- Solo el usuario, manualmente, decide compartirlo y con qué grupo o personas.
- Puede volver a hacer privado cualquier cosa que haya hecho pública.
- Las políticas RLS implementan esta regla: ningún dato compartible es legible por otros sin una decisión explícita del usuario.

### Unirse a un grupo

- Se ingresa mediante un código, como en la versión actual.
- El código tiene una vigencia definida al crearlo (por ejemplo 15 minutos o 1 hora) y deja de funcionar al vencer.
- Un código vencido no admite nuevos miembros; se genera otro. Los miembros ya admitidos no se ven afectados.
- La vigencia se comprueba en el servidor, no solo en el cliente.

### Notas de sesión

- En la fase 1 las notas se guardan solo como privadas; la opción de hacerlas públicas (la visibilidad) se agrega en la fase 3, junto con los grupos (D-015).
- En la v1 las notas de sesión son de texto. Pueden ser privadas o públicas, y nacen privadas.
- Las notas públicas no se envían al chat: quedan en el resumen de sesiones públicas del libro.
- El registro de sesiones también tiene una versión pública y una privada.
- Las notas de voz y todo lo que sea audio quedan fuera de la v1 por el espacio de almacenamiento. Cuando se aborden, serán un adjunto de la misma nota y seguirán esta misma política.

### Política de spoilers

La política etiqueta y acompaña; no bloquea. Un miembro puede no estar leyendo el libro, haberlo leído sin registrarlo en la app o no pensar leerlo nunca, y debe poder ver o escuchar igualmente.

1. **Posición visible.** Toda nota pública muestra a qué punto del libro corresponde: la posición donde terminó la sesión.
2. **Pliegue cuando se conoce el avance.** Si quien mira tiene el libro registrado y su avance está antes de la posición de la nota, la nota aparece plegada ("Nota de la página 230; tú vas en la 120: toca para verla").
3. **Sin libro registrado:** se muestra todo, con la etiqueta de posición.
4. **Opción por libro** "ya lo leí" o "no me importan los spoilers": muestra todo sin plegar.
5. **La posición es un objeto de valor** (por ejemplo `PosicionDeLectura`) con valor, unidad (página, porcentaje o tiempo) y total conocido. Así se compara entre ediciones usando el porcentaje.
6. **Cada sesión guarda su rango** (inicio y fin). Para los spoilers cuenta el final; para las estadísticas y proyecciones, el rango completo.
7. **Audio, cuando exista:** nunca reproducción automática, ni transcripción ni vista previa por defecto, y la etiqueta de posición visible antes de reproducir.
8. **Notificaciones sin contenido:** dicen solo "Ana publicó una nota de su sesión de Libro X", sin texto ni fragmentos.
9. **Chat:** botón para ocultar un mensaje como spoiler (texto difuminado hasta tocarlo).

## 13. Calendario tentativo (diciembre – marzo)

Hay unos tres meses hasta el retorno a clases. El objetivo realista no es terminar todo, sino dejar **la base sólida y las primeras funcionalidades completas**:

- **Diciembre:** este brief, backlog con sprints y criterios de aceptación, glosario del dominio, y fase 0 (refactorización y SQLite).
- **Enero:** fase 1, libros, sesiones de lectura y proyecciones personales.
- **Febrero:** fase 2, cuenta, sincronización y RLS.
- **Marzo:** inicio de fase 3 (grupos), según avance real.

Las fechas son una guía y se reajustan al terminar cada sprint. Lo importante es que al volver a clases exista una versión de Windows con valor propio, aunque no esté completa.

## 14. Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Alcance excesivo y dispersión | Una funcionalidad a la vez, lista "No ahora", definición de terminado explícita |
| Sincronización compleja | Decisiones de la sección 9 antes de programar; sesiones que solo se agregan |
| RLS mal diseñado y filtración de datos | Diseñarlo con el modelo, probarlo con usuarios de prueba distintos |
| Sobreingeniería por exceso de metodología | Regla de oro ("lo que toca, cuando toca") y límite de trabajo en curso |
| Madurez del framework (Flet) en funciones avanzadas | Pruebas rápidas de viabilidad antes de comprometer cada funcionalidad que dependa de ello (notificaciones, audio, empaquetado) |
| Costos de Supabase al crecer | Aceptado: se aborda cuando haya usuarios reales; el plan gratuito se pausa con la inactividad, tenerlo en cuenta para demostraciones |

## 15. Lista "No ahora"

Ideas valiosas que se anotan para no perderlas, pero que **no** se trabajan en la v1:

- Aplicación Android con Dart y Flutter, después de la v1 (D-009).
- Otras plataformas: macOS y web. Linux se prueba durante el desarrollo, pero su empaquetado y distribución quedan para después de la v1.
- Cuentas y funciones para menores.
- Notificaciones push remotas con FCM y Edge Functions.
- Todo lo que sea audio (notas de voz, transcripción) y los resúmenes inteligentes con IA: fuera de la v1 por el espacio de almacenamiento.
- Rankings y estadísticas comparativas (cuando existan, serán opcionales y cumplirán el principio rector).
- Monetización.

## 16. Definición de terminado

Una funcionalidad se considera terminada cuando:

1. Cumple todos los criterios de aceptación de sus historias de usuario.
2. La lógica de dominio tiene pruebas automáticas que pasan.
3. Funciona de principio a fin en la app (interfaz, aplicación, dominio y persistencia).
4. Respeta el principio rector y las reglas de privacidad (incluida RLS cuando aplica).
5. El código respeta la arquitectura y el lenguaje ubicuo, y la app arranca y funciona también en Linux (prueba de humo).
6. Está documentada: backlog actualizado y, si hubo una decisión importante, su registro.

## 17. Reglas para colaborar con asistentes de IA

Este documento también existe para mantener enfocadas a las herramientas de IA con la visión del proyecto. Al trabajar con una IA:

- Se le entrega este brief y el sprint en curso como contexto.
- Debe respetar el principio rector, la arquitectura hexagonal y el lenguaje ubicuo.
- No debe agregar funcionalidades, capas o abstracciones que el sprint actual no pida.
- No debe introducir dependencias de librerías en el dominio.
- Ante una duda de alcance, debe preguntar o señalar el conflicto, no decidir por su cuenta.
- Los cambios se proponen pequeños y alineados con la definición de terminado.

## 18. Decisiones abiertas

- API de libros a usar (Open Library, Google Books u otra) y su política de uso.
- Formato de empaquetado e instalador para Windows.
- Qué datos concretos de cada libro pueden compartirse y con qué granularidad (por grupo o por miembro).
- Qué vigencias del código de grupo se ofrecerán (por ejemplo 15 minutos o 1 hora) y si el creador puede revocarlo antes de que venza.
- Detalle de la interfaz de spoilers: cómo se pliegan las notas por delante del avance y dónde se configura la opción "ya lo leí".
- Si se renombran el repositorio y la carpeta del proyecto de TimeTurner a Leer Juntos.
    - El Cambio de Nombre ser realizará a lo largo del poryecto, al finalizar el ultimo Sprint (y antes de empaquetar la app, ya están todos los archivos y carpetas nombradas como LeerJuntos )