# Contrato compartido

Reglas que deben cumplir todas las implementaciones de Leer Juntos (hoy Python;
después Flutter, D-009). Los archivos de `vectores/` son la especificación: para
cambiar una regla, primero se cambia el vector y después el código.

## `vectores/posicion_de_lectura.json`

- `tolerancia`: diferencia máxima aceptada al comparar porcentajes.
- `casos`: lista de casos.

| Campo | Contenido |
|---|---|
| `caso` | Nombre único y descriptivo |
| `valor` | Número: página o porcentaje |
| `unidad` | `PAGINA` o `PORCENTAJE` |
| `total` | Total de páginas de la edición, o `null` si no se conoce |
| `esperado` | `{"porcentaje": número o null}` o `{"error": true}` |

- `porcentaje` no se redondea. `null` significa que no se puede calcular.
- `error` significa que la posición no se puede crear. El tipo de excepción
  depende del lenguaje.
- Una página es entera si no tiene parte decimal: `12.0` es válida, `12.5` no.