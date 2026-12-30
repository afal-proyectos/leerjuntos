"""Diálogo 16 - Agregar una sesión de lectura sin cronómetro."""

import flet as ft
from dominio.servicio_sesion_manual import ServicioSesionManual

from presentacion.ui_comun import (
    AZULHARRY,
    BLANCO,
    NARANJOHARRY,
    ROJO,
    boton,
    campo_nota,
    texto,
)


def _leer_entero(campo: ft.TextField, defecto: int | None = None) -> int | None:
    """Devuelve el entero del campo; `defecto` si está vacío; None si no es válido."""
    valor = (campo.value or "").strip()
    if not valor:
        return defecto
    try:
        return int(valor)
    except ValueError:
        return None


def crear_dialogo(ui) -> ft.AlertDialog:
    libro = ui.libro_activo
    servicio = ServicioSesionManual(ui.repo_sesiones, ui.controlador.repo_libros)

    pag_ini = ft.TextField(
        label="Página inicial",
        value=str(ui.pagina_sugerida()),
        keyboard_type=ft.KeyboardType.NUMBER,
        autofocus=True,
        color=AZULHARRY,
    )
    pag_fin = ft.TextField(
        label="Página final",
        keyboard_type=ft.KeyboardType.NUMBER,
        color=AZULHARRY,
    )
    horas = ft.TextField(
        label="Horas",
        value="0",
        keyboard_type=ft.KeyboardType.NUMBER,
        expand=True,
        color=AZULHARRY,
    )
    minutos = ft.TextField(
        label="Minutos",
        value="0",
        keyboard_type=ft.KeyboardType.NUMBER,
        expand=True,
        color=AZULHARRY,
    )
    nota, bloque_nota = campo_nota()
    error = ft.Text("", color=ROJO, size=12)

    def cancelar(e) -> None:
        ui.cerrar_dialogo()

    def guardar(e) -> None:
        ini = _leer_entero(pag_ini)
        fin = _leer_entero(pag_fin)
        h = _leer_entero(horas, 0)
        m = _leer_entero(minutos, 0)

        if None in (ini, fin, h, m) or h < 0 or m < 0:
            error.value = "Completa los campos con números enteros positivos."
            ui.page.update()
            return

        texto_nota = nota.value or ""
        try:  # antes de guardar la sesión
            ui.servicio_notas.validar_nota_opcional(texto_nota)
        except ValueError as ex:
            error.value = str(ex)
            ui.page.update()
            return

        exito, mensaje, sesion = servicio.agregar_sesion(
            libro=libro,
            usuario_id=ui.usuario["id_usuario"],
            pagina_inicio=ini,
            pagina_fin=fin,
            minutos=h * 60 + m,
        )
        if not exito:
            error.value = mensaje
            ui.page.update()
            return

        # se muestra como aviso en Inicio
        ui.mensaje = mensaje + ui.servicio_notas.agregar_nota_opcional(
            sesion, texto_nota
        )
        ui.cerrar_dialogo()
        ui.refrescar_vista()

    return ft.AlertDialog(
        modal=True,
        bgcolor=BLANCO,
        title=ft.Text(
            "Agregar sesión sin cronómetro",
            color=AZULHARRY,
            text_align=ft.TextAlign.CENTER,
            weight=ft.FontWeight.BOLD,
        ),
        content=ft.Column(
            [
                pag_ini,
                pag_fin,
                ft.Row([horas, minutos], spacing=8),
                texto(
                    "Se registrará con la fecha y hora actuales.",
                    11,
                    color=AZULHARRY,
                ),
                bloque_nota,
                error,
            ],
            tight=True,
            width=300,
            scroll=ft.ScrollMode.AUTO,
        ),
        actions=[
            ft.Row(
                controls=[
                    boton(ft.Text("Cancelar", color=BLANCO), cancelar, bgcolor=ROJO),
                    boton(
                        ft.Text("Guardar", color=AZULHARRY),
                        guardar,
                        bgcolor=NARANJOHARRY,
                        expand=True,
                    ),
                ]
            )
        ],
    )
