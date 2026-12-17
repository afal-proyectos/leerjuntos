"""Diálogo 18 - Confirmar la eliminación de un libro de la biblioteca."""

import flet as ft

from presentacion.ui_comun import AZULHARRY, BLANCO, NARANJOHARRY, ROJO, boton


def _detalle_sesiones(n: int) -> str:
    if n == 0:
        return "No tiene sesiones registradas."
    if n == 1:
        return "Su sesión de lectura dejará de contar en tus estadísticas."
    return f"Sus {n} sesiones de lectura dejarán de contar en tus estadísticas."


def crear_dialogo(ui, libro, sesiones: int) -> ft.AlertDialog:
    error = ft.Text("", color=ROJO, size=12)

    def cancelar(e) -> None:
        ui.cerrar_dialogo()

    def eliminar(e) -> None:
        if not ui.controlador.borrar_libro(libro.id_libro):
            error.value = "El libro ya no está en tu biblioteca."
            ui.page.update()
            return
        ui.libro_borrado(libro)
        ui.cerrar_dialogo()
        ui.refrescar_vista()

    return ft.AlertDialog(
        modal=True,
        bgcolor=BLANCO,
        title=ft.Text(
            "Eliminar libro",
            color=AZULHARRY,
            text_align=ft.TextAlign.CENTER,
            weight=ft.FontWeight.BOLD,
        ),
        content=ft.Column(
            [
                ft.Text(
                    f"¿Eliminar «{libro.titulo}» de tu biblioteca?", color=AZULHARRY
                ),
                ft.Text(_detalle_sesiones(sesiones), color=AZULHARRY, size=12),
                ft.Text("No podrás deshacerlo desde la app.", color=AZULHARRY, size=12),
                error,
            ],
            tight=True,
            width=300,
        ),
        actions=[
            boton(ft.Text("Cancelar", color=AZULHARRY), cancelar, bgcolor=NARANJOHARRY),
            boton(ft.Text("Eliminar", color=BLANCO), eliminar, bgcolor=ROJO),
        ],
    )
