"""Diálogo 21 - Confirmar el borrado de una nota de sesión."""

import flet as ft

from presentacion.ui_comun import AZULHARRY, BLANCO, NARANJOHARRY, ROJO, boton


def crear_dialogo(ui, nota) -> ft.AlertDialog:
    error = ft.Text("", color=ROJO, size=12)

    def cancelar(e) -> None:
        ui.cerrar_dialogo()

    def borrar(e) -> None:
        if not ui.servicio_notas.borrar_nota(nota.id_nota):
            error.value = "La nota ya no existe."
            ui.page.update()
            return
        ui.cerrar_dialogo()
        ui.refrescar_vista()

    return ft.AlertDialog(
        modal=True,
        bgcolor=BLANCO,
        title=ft.Text(
            "Borrar nota",
            color=AZULHARRY,
            text_align=ft.TextAlign.CENTER,
            weight=ft.FontWeight.BOLD,
        ),
        content=ft.Column(
            [
                ft.Text("¿Borrar esta nota? La sesión se conserva.", color=AZULHARRY),
                ft.Text("No podrás deshacerlo desde la app.", color=AZULHARRY, size=12),
                error,
            ],
            tight=True,
            width=300,
        ),
        actions=[
            boton(ft.Text("Cancelar", color=AZULHARRY), cancelar, bgcolor=NARANJOHARRY),
            boton(ft.Text("Borrar", color=BLANCO), borrar, bgcolor=ROJO),
        ],
    )
