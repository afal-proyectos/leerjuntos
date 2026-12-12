# Sprint 0.1 — Refactorización y base de persistencia (resultados)

*Pegar esta sección en `documentacion/01_backlog.md`.*

**Sprint Goal:** dejar la app funcionando sobre SQLite local, con el dominio desacoplado de la infraestructura, la persistencia dividida por agregado y pruebas automáticas del dominio que pasan, sin cambiar lo que el lector ve en la interfaz.

**Resultado:** cumplido. 140 pruebas automáticas pasan con un solo comando (`pytest` desde `app/`) y el recorrido manual completo (cuenta, libro, sesión con cronómetro, sesión manual, estadísticas, cerrar y reabrir) funciona sobre SQLite.

## Historias

| HU | Título | Estado |
| --- | --- | --- |
| HU-0.1 | Puertos de persistencia por agregado | Terminada |
| HU-0.2 | Dominio sin dependencias de infraestructura | Terminada |
| HU-0.3 | Repositorios en memoria para pruebas | Terminada |
| HU-0.4 | Pruebas automáticas del dominio | Terminada |
| HU-0.5 | Conexión SQLite con ruta definida y migraciones | Terminada |
| HU-0.6 | Esquema inicial de libros, sesiones y usuarios | Terminada |
| HU-0.7 | Adaptador SQLite de libros | Terminada |
| HU-0.8 | Adaptador SQLite de sesiones | Terminada |
| HU-0.9 | Adaptador SQLite de usuarios | Terminada |
| HU-0.10 | Pruebas de los adaptadores SQLite (contrato compartido) | Terminada |
| HU-0.11 | Composición en `main.py` con SQLite | Terminada |
| HU-0.12 | Cierre del sprint | Ver lista de cierre |

## Decisiones tomadas durante el sprint

Detalle en `08_registro_de_decisiones.md`: sin ORM (D-001), puertos por agregado (D-002), ruta provisoria (D-003), `apodo_clave` (D-004), borrado lógico y sesiones de libros borrados (D-005), total de páginas mínimo (D-006), conexión por operación (D-007) y fechas UTC (D-008).

## Hallazgos de HU-0.4

- `CalculadorProyecciones`: con velocidad cero usa un valor inventado de 0,5 págs/min y entrega una estimación que parece real.
- `estimar_tiempo_restante` toma `sesiones[0].pagina_inicio` sin ordenar ni filtrar por estado.

## Backlog: ideas y pendientes surgidos (no entran al código)

**Para la fase 1**
- Botones de editar y borrar libro y de descartar sesión en la interfaz; mostrar el mensaje de D-006 al editar el total de páginas.
- Decidir qué hacer con `CalculadorProyecciones` cuando no hay velocidad calculable (en vez del 0,5 inventado) y ordenar/filtrar las sesiones antes de usarlas.

**Para la fase 2 (cuenta y sincronización)**
- Contraseñas: hoy SHA-256 sin sal. Reemplazarlo por Supabase Auth en lugar de endurecerlo.
- Revisar `data_esquema/esquema_supabase.sql`: las políticas RLS actuales de grupos, miembros, mensajes y `profiles` son temporales (`USING (true)`). Diseñar RLS con el modelo de datos, probado con usuarios distintos.
- Decidir la regla de "revivir" un registro borrado al sincronizar (hoy guardar un registro borrado no lo revive).
- Una sesión guardada en estado PAUSADA perdería el inicio de la pausa en curso; solo importa si algún día se guardan sesiones a medias (por ejemplo para recuperarse de un cierre inesperado).
- Renombrar `repo_hibirido.py` (error de tipeo) al retomarlo.

**Limpieza menor**
- Corregir las anotaciones de retorno de `crear_grupo` y `unirse_a_grupo` (`list[Grupo | None]` debería ser `Grupo | None`).
- Retirar `calcular_proyecciones.py` de bloques viejos comentados y el código de compatibilidad con versiones antiguas de Flet cuando se fije la versión mínima.
- Corregir los nombres con errores del documento de arquitectura (`requeriments`, `readmi`, `.env.eaxample`, `.pmul`) y escribir el README.

**Fase 6 / cierre del proyecto**
- Ruta definitiva del archivo SQLite en Windows (por ejemplo con `platformdirs`).

## Lecciones del sprint

- **Funcionó:** una historia a la vez; las pruebas de contrato compartidas detectaron una diferencia real entre memoria y SQLite (`editar_libro` cambiaba el dueño en memoria); las migraciones atómicas evitaron bases a medias.
- **A mejorar:** varios cambios quedaron a medias tras un renombrado (`ui.repo` → `ui.repo_sesiones`, un mensaje de error). Tras renombrar algo, buscar el nombre antiguo en todo el proyecto y correr `pytest` completo antes de cerrar la historia.