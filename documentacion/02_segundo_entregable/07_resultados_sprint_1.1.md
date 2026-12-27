# Sprint 1.1 — Biblioteca completa (resultados)

*Pegar esta sección en `documentacion/01_backlog.md`.*

**Sprint Goal:** el lector administra su biblioteca completa desde la interfaz: agrega libros buscándolos por título o autor (datos y portada desde Open Library, con ingreso manual siempre disponible), los edita y los borra, y descarta sesiones registradas por error. Las reglas de negocio viven en el dominio y todo sigue funcionando sin internet.

**Resultado:** cumplido. 219 pruebas automáticas pasan con un solo comando (`pytest` desde `app/`) y el recorrido manual completo funciona, también sin conexión.

## Historias

| HU | Título | Estado |
| --- | --- | --- |
| HU-1.1 | Correcciones heredadas del Sprint 0.1 | Terminada |
| HU-1.2 | Editar un libro desde la interfaz | Terminada |
| HU-1.3 | Borrar un libro desde la interfaz | Terminada |
| HU-1.4 | Descartar una sesión desde la interfaz | Terminada |
| HU-1.5 | Puerto de catálogo y adaptador de Open Library | Terminada |
| HU-1.6 | Agregar un libro buscándolo | Terminada |
| HU-1.7 | Portadas con caché local | Terminada |
| HU-1.8 | Cierre del sprint | Ver lista de cierre |

## Decisiones tomadas durante el sprint

Detalle en `03_registro_decisiones.md`: Android con Dart y Flutter después de la v1 (D-009), Open Library como catálogo (D-010), puertos `CatalogoLibros` y `AlmacenPortadas` con adaptadores en `externos/` (D-011), portadas con caché local (D-012), sin modificar la biblioteca con una sesión en curso (D-013) y modo lectura, diferido (D-014).

## Hallazgos de la spike (HU-1.5)

Open Library entrega siempre título y clave; el autor falta en ~1 de cada 10 resultados en español, el total de páginas en ~2 de 10 (y es una mediana entre ediciones), y la portada en ~5 de 10. El campo `subject` no sirve como género. La URL de portada por `cover_i` responde con una imagen.

## Backlog: ideas y pendientes surgidos (no entran al código)

**Para el Sprint 1.2 y 1.3 (fase 1)**
- Notas de sesión privadas y `PosicionDeLectura` (Sprint 1.2).
- Proyecciones y metas; reemplazar el valor inventado de 0,5 págs/min (Sprint 1.3).
- Modo lectura (D-014), al completar las funciones de la fase 1.

**Para la fase 3 (grupos)**
- Al mostrar libros de otros miembros, la app de quien mira descargaría la URL de portada del otro: decidir si se permite cualquier URL o solo la del catálogo (privacidad de la IP).

**Limpieza menor**
- Renombrar `puede_modificar_libros()` a `puede_modificar_biblioteca()`, ahora que también cubre sesiones.
- Unificar la creación de imágenes en base64 de `estadisticas.py` (`_imagen`) con `ui_comun._imagen_desde_archivo`.
- Si leer los archivos de portada en cada render pesara, guardar el base64 en memoria.

**Fuera de la v1 / más adelante**
- Cambiar la portada eligiendo otra desde el catálogo (requiere miniaturas en los resultados).
- Subir una portada propia desde el dispositivo (no sincroniza sin Supabase Storage).
- Limpieza de portadas huérfanas y archivos `.tmp` sobrantes.
- Restaurar libros borrados (papelera).
- Búsqueda por ISBN o código de barras.

## Lecciones del sprint

- **Funcionó:** hacer la spike antes de escribir el mapeo evitó precargar géneros absurdos en las estadísticas; inyectar la función de descarga y el reloj permitió probar sin internet ni esperas; las pruebas de arquitectura automatizaron una regla que antes se revisaba a mano.
- **A mejorar:** varios criterios de aceptación quedaron desfasados de las decisiones que se tomaron después (la portada en la edición, el bloqueo con una sesión en curso). Al abrir cada historia, releer los criterios de las historias vecinas. Además, las vistas no tienen pruebas automáticas: conviene seguir extrayendo la lógica a clases sin Flet, como `CargadorPortadas`.