"""Vista 02 - Biblioteca completa (del último leído al más antiguo)."""

import flet as ft

from presentacion.ui_comun import (
    AZULHARRY,
    BLANCO,
    GRIS_BARRA,
    NARANJOHARRY,
    ROJO,
    encabezado,
    portada_libro,
    tarjeta,
    texto,
)

FONDO = GRIS_BARRA


def _boton_icono(
    icono, tooltip: str, on_click, bgcolor=NARANJOHARRY, color=AZULHARRY
) -> ft.Container:
    return ft.Container(
        content=ft.IconButton(
            icon=icono, icon_color=color, tooltip=tooltip, on_click=on_click
        ),
        bgcolor=bgcolor,
        border_radius=8,
    )


def construir(ui) -> ft.Control:
    filas = [encabezado("Biblioteca", lambda e: ui.navegar("v01_inicio"))]
    resumen = ui.resumen_libros()

    if not resumen:
        filas.append(texto("Aún no hay libros registrados.", color=AZULHARRY))

    for r in resumen:
        libro = r["libro"]
        n_sesiones = len(r["sesiones"])

        def elegir(e, libro=libro) -> None:
            ui.seleccionar_libro(libro)
            ui.navegar("v01_inicio")

        def ver_estadisticas(e, libro=libro) -> None:
            ui.navegar("v03_estadistica_libro", libro=libro)

        def editar(e, libro=libro) -> None:
            if ui.puede_modificar_biblioteca():
                ui.abrir_dialogo("v17_editar_libro", libro=libro)

        def eliminar(e, libro=libro, n=n_sesiones) -> None:
            if ui.puede_modificar_biblioteca():
                ui.abrir_dialogo("v18_eliminar_libro", libro=libro, sesiones=n)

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
        acciones = ft.Column(
            [
                _boton_icono(ft.Icons.EDIT, "Editar libro", editar),
                _boton_icono(
                    ft.Icons.SHOW_CHART, "Estadísticas del libro", ver_estadisticas
                ),
                _boton_icono(ft.Icons.DELETE, "Eliminar libro", eliminar, ROJO, BLANCO),
            ],
            spacing=6,
        )
        fila_libro = ft.Row(
            [portada_libro(ui, libro), ft.Container(content=contenido, expand=True)],
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        filas.append(
            ft.Row(
                [
                    tarjeta(fila_libro, on_click=elegir, expand=True, bgcolor=BLANCO),
                    acciones,
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            )
        )

    return ft.Column(filas, spacing=10)
