# Leer Juntos · HU-1.15: apuntes y plan

Sprint 1.2 · Notas de sesión privadas · 29 de diciembre de 2026

## Texto desplegable

Es de **esfuerzo bajo** y la recomendación es incluirlo en este sprint. Flet trae `ExpansionTile`, así que no requiere dependencias ni cambios en la base. Cada nota se vería cerrada, con fecha y posición, y al tocarla mostraría el texto, “Editar” y “Borrar”.

## Ideas para más adelante

| Idea | Esfuerzo | Qué implica |
| --- | --- | --- |
| Negritas y cursivas con marcas (`**así**`) | Bajo a medio | Se guardan en el mismo campo de texto y se muestran con `ft.Markdown` |
| Editor que muestre el formato mientras escribes | Alto | El `TextField` de Flet es para texto plano |
| Nota marcada como “cita textual” | Bajo a medio | Una migración con el tipo de nota y un estilo propio al mostrarla |
| Ortografía con botón “Revisar” (Windows) | Medio | Una librería nueva y un diccionario en español |
| Subrayado de errores mientras escribes (Windows) | Alto | No lo trae Flet |

Son estimaciones relativas, sin una prueba previa de cada idea.

### Ortografía

La revisión integrada de Flutter, la base de Flet, [solo funciona en Android e iOS](https://pub.dev/documentation/universal_spell_check/0.1.2/). En la futura versión Android sería mucho más barata. En escritorio existen paquetes de terceros para Flutter, pero habría que integrarlos en Flet.

### Cuidados si se usa Markdown

- Las marcas contarían dentro de los 2000 caracteres.
- Habría que desactivar o limitar imágenes y enlaces, porque una imagen remota haría que la app se conecte a internet desde una nota privada.
- Android tendría que interpretar las marcas igual, así que entrarían en el contrato compartido.

**Recomendación:** anotar estas ideas en el backlog y, si se retoma una, empezar por la cita textual, que encaja bien con una app de lectura y es acotada.

## Plan para HU-1.15

Pendiente de tu confirmación.

- Una tarjeta “Notas” en la vista 03 (no en la 08), ordenada por fecha de sesión, con las notas desplegables.
- Los diálogos `v20_editar_nota` y `v21_eliminar_nota`.
- El aviso en `v19_descartar_sesion` de que la nota también dejará de verse.
