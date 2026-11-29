"""Diálogo 10 - Ingreso con usuario existente (o paso a crear cuenta)."""

import flet as ft

from presentacion.ui_comun import (
    AZUL,
    AZULHARRY,
    BLANCO,
    NARANJOHARRY,
    ROJO,
    boton,
)


def crear_dialogo(ui, mensaje: str = "") -> ft.AlertDialog:
    error = ft.Text("", color=BLANCO, size=12)

    def ingresar(e) -> None:
        exito, mensaje, usuario = ui.servicio_auth.iniciar_sesion(
            apodo.value or "", clave.value or ""
        )
        if not exito:
            error.value = mensaje
            ui.page.update()
            return
        ui.iniciar_sesion_usuario(usuario)

    def nueva_cuenta(e) -> None:
        ui.abrir_dialogo("11_nueva_cuenta")

    apodo = ft.TextField(
        label=ft.Text(
            "Apodo",
            color=BLANCO,
        ),
        max_length=8,
        autofocus=True,
        color=BLANCO,
    )
    clave = ft.TextField(
        label=ft.Text(
            "Contraseña",
            color=BLANCO,
        ),
        password=True,
        can_reveal_password=True,
        max_length=8,
        color=BLANCO,
        on_submit=ingresar,
    )

    return ft.AlertDialog(
        modal=True,
        bgcolor=AZULHARRY,
        title=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Text(
                    "TIME TURNER",
                    color=BLANCO,
                    text_align=ft.TextAlign.CENTER,
                    size=40,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Text(
                    "Mide tu lectura, conoce tu ritmo y sabe exactamente cuándo terminarás cada libro",
                    color=BLANCO,
                    text_align=ft.TextAlign.CENTER,
                    size=14,
                ),
            ],
        ),
        content=ft.Column(
            [ft.Text(mensaje, color=AZUL, size=12), apodo, clave, error],
            tight=True,
            width=300,
        ),
        actions=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                boton(
                    texto=ft.Text("Ingresar", color=AZULHARRY),
                    on_click=ingresar,
                    bgcolor=NARANJOHARRY,
                ),
                boton(
                    texto=ft.Text("Crear cuenta", color=BLANCO),
                    on_click=nueva_cuenta,
                    bgcolor=ROJO,
                ),
            ],
        ),
    )
