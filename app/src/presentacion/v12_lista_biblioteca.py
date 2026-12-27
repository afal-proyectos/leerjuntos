"""Diálogo 12 - Últimos 4 libros leídos (incluye el actual) y acceso a la biblioteca."""

import flet as ft

from presentacion.ui_comun import (
    AZULHARRY,
    BLANCO,
    GRIS_BARRA,
    NARANJOHARRY,
    ROJO,
    boton,
    portada_libro,
    tarjeta,
    texto,
)


def crear_dialogo(ui) -> ft.AlertDialog:
    def elegir(libro) -> None:
        ui.seleccionar_libro(libro)  # si hay sesión en curso, deja un aviso en Inicio
        ui.cerrar_dialogo()
        ui.navegar("v01_inicio")

    def ver_toda(e) -> None:
        ui.cerrar_dialogo()
        ui.navegar("v02_biblioteca_completa")

    items = []
    for r in ui.resumen_libros()[:4]:
        libro = r["libro"]
        contenido = ft.Column(
            [
                texto(libro.autor, 11, color=AZULHARRY),
                texto(libro.titulo, 16, negrita=True, color=AZULHARRY),
                ft.ProgressBar(
                    value=r["porcentaje"] / 100, color=AZULHARRY, bgcolor=GRIS_BARRA
                ),
                texto(
                    f"{r['pagina_actual']}/{libro.total_paginas} págs · {r['porcentaje']}%",
                    11,
                    color=AZULHARRY,
                ),
            ],
            spacing=3,
        )
        fila_libro = ft.Row(
            [
                portada_libro(ui, libro, 40, 60),
                ft.Container(content=contenido, expand=True),
            ],
            spacing=8,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        items.append(
            tarjeta(fila_libro, on_click=lambda e, l=libro: elegir(l), bgcolor=BLANCO)
        )

    if not items:
        items.append(texto("Aún no tienes libros registrados.", color=AZULHARRY))

    items.append(
        boton(
            ft.Text("Ver toda la biblioteca", color=AZULHARRY),
            ver_toda,
            icono=ft.Icons.MENU_BOOK,
            bgcolor=NARANJOHARRY,
            expand=True,
        )
    )

    return ft.AlertDialog(
        modal=True,
        bgcolor=GRIS_BARRA,
        title=ft.Text(
            "Mis últimos lecturas",
            color=AZULHARRY,
            weight=ft.FontWeight.BOLD,
            text_align=ft.TextAlign.CENTER,
        ),
        content=ft.Column(
            items, tight=True, spacing=8, width=340, scroll=ft.ScrollMode.AUTO
        ),
        actions=[
            boton(
                ft.Text("Cerrar", color=BLANCO),
                lambda e: ui.cerrar_dialogo(),
                bgcolor=ROJO,
                expand=True,
            )
        ],
    )
