"""Diálogo 19 - Confirmar el descarte de una sesión de lectura."""

import flet as ft

from presentacion.ui_comun import (
    AZULHARRY,
    BLANCO,
    NARANJOHARRY,
    ROJO,
    boton,
    fmt_fecha_hora,
    fmt_minutos,
)


def crear_dialogo(ui, sesion) -> ft.AlertDialog:
    error = ft.Text("", color=ROJO, size=12)
    paginas = sesion.calcular_paginas_leidas()

    def cancelar(e) -> None:
        ui.cerrar_dialogo()

    def descartar(e) -> None:
        if not ui.controlador.descartar_sesion(sesion.id_sesion):
            error.value = "La sesión ya no está registrada."
            ui.page.update()
            return
        ui.cerrar_dialogo()
        ui.refrescar_vista()

    aviso_nota = (
        "Su nota también dejará de verse."
        if ui.servicio_notas.tiene_nota(sesion)
        else ""
    )

    return ft.AlertDialog(
        modal=True,
        bgcolor=BLANCO,
        title=ft.Text(
            "Descartar sesión",
            color=AZULHARRY,
            text_align=ft.TextAlign.CENTER,
            weight=ft.FontWeight.BOLD,
        ),
        content=ft.Column(
            [
                ft.Text(
                    f"¿Descartar la sesión del {fmt_fecha_hora(sesion.inicio_utc)}?",
                    color=AZULHARRY,
                ),
                ft.Text(
                    f"Páginas {sesion.pagina_inicio} a {sesion.pagina_fin} "
                    f"({paginas} págs, {fmt_minutos(sesion.calcular_minutos_netos())}).",
                    color=AZULHARRY,
                    size=12,
                ),
                ft.Text(
                    "Dejará de contar en tus estadísticas y proyecciones. "
                    "No podrás deshacerlo desde la app.",
                    color=AZULHARRY,
                    size=12,
                ),
                ft.Text(aviso_nota, color=AZULHARRY, size=12, visible=bool(aviso_nota)),
                error,
            ],
            tight=True,
            width=300,
        ),
        actions=[
            boton(ft.Text("Cancelar", color=AZULHARRY), cancelar, bgcolor=NARANJOHARRY),
            boton(ft.Text("Descartar", color=BLANCO), descartar, bgcolor=ROJO),
        ],
    )
