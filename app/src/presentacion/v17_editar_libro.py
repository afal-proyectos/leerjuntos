"""Diálogo 17 - Editar los datos de un libro de la biblioteca."""

import flet as ft
from dominio.models_libro import Libro

from presentacion.ui_comun import AZULHARRY, BLANCO, NARANJOHARRY, ROJO, boton


def crear_dialogo(ui, libro) -> ft.AlertDialog:
    titulo = ft.TextField(
        label="Título", value=libro.titulo, autofocus=True, color=AZULHARRY
    )
    autor = ft.TextField(label="Autor", value=libro.autor, color=AZULHARRY)
    genero = ft.TextField(label="Género literario", value=libro.genero, color=AZULHARRY)
    paginas = ft.TextField(
        label="Total de páginas",
        value=str(libro.total_paginas),
        keyboard_type=ft.KeyboardType.NUMBER,
        color=AZULHARRY,
    )
    portada = ft.TextField(
        label="URL de la portada (opcional, https)",
        value=libro.portada_url,
        color=AZULHARRY,
    )
    error = ft.Text("", color=ROJO, size=12)

    def mostrar_error(mensaje: str) -> None:
        error.value = mensaje
        ui.page.update()

    def cancelar(e) -> None:
        ui.cerrar_dialogo()

    def guardar(e) -> None:
        if not (titulo.value or "").strip() or not (autor.value or "").strip():
            mostrar_error("El título y el autor son obligatorios.")
            return
        try:
            total = int((paginas.value or "").strip())
        except ValueError:
            mostrar_error("Ingresa un total de páginas válido.")
            return

        try:
            # Se arma una copia nueva: si algo falla, el libro activo de la UI no se toca.
            # El constructor de Libro valida "total > 0"; el controlador, D-006 y la URL.
            editado = Libro(
                id_libro=libro.id_libro,
                usuario_id=libro.usuario_id,
                titulo=titulo.value.strip(),
                autor=autor.value.strip(),
                genero=(genero.value or "").strip(),
                total_paginas=total,
                portada_url=(portada.value or "").strip(),
            )
            if not ui.controlador.editar_libro(editado):
                mostrar_error("El libro ya no está en tu biblioteca.")
                return
        except ValueError as ex:
            mostrar_error(str(ex))
            return

        ui.portadas.portada_cambio(libro.portada_url, editado)
        ui.libro_editado(editado)
        ui.cerrar_dialogo()
        ui.refrescar_vista()

    return ft.AlertDialog(
        modal=True,
        bgcolor=BLANCO,
        title=ft.Text(
            "Editar libro",
            color=AZULHARRY,
            text_align=ft.TextAlign.CENTER,
            weight=ft.FontWeight.BOLD,
        ),
        content=ft.Column(
            [titulo, autor, genero, paginas, portada, error],
            tight=True,
            width=300,
            scroll=ft.ScrollMode.AUTO,
        ),
        actions=[
            boton(ft.Text("Cancelar", color=BLANCO), cancelar, bgcolor=ROJO),
            boton(ft.Text("Guardar", color=AZULHARRY), guardar, bgcolor=NARANJOHARRY),
        ],
    )
