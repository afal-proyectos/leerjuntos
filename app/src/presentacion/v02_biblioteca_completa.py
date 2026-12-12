"""Vista 02 - Biblioteca completa (del último leído al más antiguo)."""

import flet as ft

from presentacion.ui_comun import (
    AZULHARRY,
    BLANCO,
    GRIS_BARRA,
    NARANJOHARRY,
    encabezado,
    tarjeta,
    texto,
)

FONDO = GRIS_BARRA


def construir(ui) -> ft.Control:
    filas = [encabezado("Biblioteca", lambda e: ui.navegar("v01_inicio"))]
    resumen = ui.resumen_libros()

    if not resumen:
        filas.append(texto("Aún no hay libros registrados.", color=AZULHARRY))

    for r in resumen:
        libro = r["libro"]

        def elegir(e, libro=libro) -> None:
            ui.seleccionar_libro(libro)
            ui.navegar("v01_inicio")

        def ver_estadisticas(e, libro=libro) -> None:
            ui.navegar("v03_estadistica_libro", libro=libro)

        contenido = ft.Column(
            [
                texto(libro.autor, 12, color=AZULHARRY),
                texto(libro.titulo, 17, color=AZULHARRY, negrita=True),
                ft.ProgressBar(
                    value=r["porcentaje"] / 100, color=AZULHARRY, bgcolor=GRIS_BARRA
                ),
                texto(f"{r['porcentaje']}%", 12, color=AZULHARRY),
            ],
            spacing=4,
        )
        boton_stats = ft.Container(
            content=ft.IconButton(
                icon=ft.Icons.SHOW_CHART,
                icon_color=AZULHARRY,
                tooltip="Estadísticas del libro",
                on_click=ver_estadisticas,
            ),
            bgcolor=NARANJOHARRY,
            border_radius=8,
        )
        filas.append(
            ft.Row(
                [
                    tarjeta(contenido, on_click=elegir, expand=True, bgcolor=BLANCO),
                    boton_stats,
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            )
        )

    return ft.Column(filas, spacing=10)
