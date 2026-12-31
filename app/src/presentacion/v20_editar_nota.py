"""Diálogo 20 - Editar el texto de una nota de sesión."""

import flet as ft

from presentacion.ui_comun import (
    AZULHARRY,
    BLANCO,
    NARANJOHARRY,
    ROJO,
    boton,
    campo_nota,
)


def crear_dialogo(ui, nota) -> ft.AlertDialog:
    campo, bloque = campo_nota()
    campo.value = nota.texto
    campo.autofocus = True
    error = ft.Text("", color=ROJO, size=12)

    def mostrar_error(mensaje: str) -> None:
        error.value = mensaje
        ui.page.update()

    def cancelar(e) -> None:
        ui.cerrar_dialogo()

    def guardar(e) -> None:
        nuevo = campo.value or ""
        try:
            guardada = ui.servicio_notas.editar_nota(nota, nuevo)
        except ValueError as ex:
            ayuda = "" if nuevo.strip() else " Si quieres quitarla, usa «Borrar»."
            mostrar_error(f"{ex}{ayuda}")
            return
        if not guardada:
            mostrar_error("La nota ya no existe.")
            return
        ui.cerrar_dialogo()
        ui.refrescar_vista()

    return ft.AlertDialog(
        modal=True,
        bgcolor=BLANCO,
        title=ft.Text(
            "Editar nota",
            color=AZULHARRY,
            text_align=ft.TextAlign.CENTER,
            weight=ft.FontWeight.BOLD,
        ),
        content=ft.Column(
            [bloque, error], tight=True, width=300, scroll=ft.ScrollMode.AUTO
        ),
        actions=[
            boton(ft.Text("Cancelar", color=BLANCO), cancelar, bgcolor=ROJO),
            boton(ft.Text("Guardar", color=AZULHARRY), guardar, bgcolor=NARANJOHARRY),
        ],
    )
