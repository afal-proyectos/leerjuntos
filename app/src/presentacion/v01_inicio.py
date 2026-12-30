"""Vista 01 - Inicio: saludo, libro actual, acceso a biblioteca y cronómetro."""

import flet as ft
from dominio.models_sesion import EstadoSesion

from presentacion.ui_comun import (
    AZULHARRY,
    BLANCO,
    NARANJOHARRY,
    ROJO,
    VERDEHARRY,
    boton,
    campo_nota,
    contenido_boton,
    tarjeta,
    texto,
)


def construir(ui) -> ft.Control:
    libro = ui.libro_activo

    reloj = ft.Text(
        ui.cronometro_texto(), size=64, weight=ft.FontWeight.BOLD, color=BLANCO
    )
    aviso = ft.Text(ui.mensaje, size=13, color=BLANCO, text_align=ft.TextAlign.CENTER)

    # --- Ocultar/mostrar cronómetro (solo visual) ---
    oculto = getattr(ui, "reloj_oculto", False)  # persiste al navegar entre vistas
    frase = ft.Text(
        "Leer es más que una tarea",
        size=24,
        weight=ft.FontWeight.BOLD,
        color=BLANCO,
        text_align=ft.TextAlign.CENTER,
    )
    reloj.visible = not oculto
    frase.visible = oculto

    btn_ojo = ft.IconButton(
        icon=ft.Icons.VISIBILITY_OFF if not oculto else ft.Icons.VISIBILITY,
        icon_color=BLANCO,
        tooltip="Ocultar / mostrar cronómetro",
    )

    def alternar_reloj(e) -> None:
        ui.reloj_oculto = not getattr(ui, "reloj_oculto", False)
        reloj.visible = not ui.reloj_oculto
        frase.visible = ui.reloj_oculto
        btn_ojo.icon = (
            ft.Icons.VISIBILITY if ui.reloj_oculto else ft.Icons.VISIBILITY_OFF
        )
        ui.page.update()

    btn_ojo.on_click = alternar_reloj
    btn_inicio = boton(
        texto=ft.Text("Inicio", color=AZULHARRY),
        icono=ft.Icons.PLAY_ARROW,
        bgcolor=VERDEHARRY,
        expand=True,
    )
    btn_pausa = boton(
        texto=ft.Text("Pausa", color=AZULHARRY),
        icono=ft.Icons.PAUSE,
        bgcolor=NARANJOHARRY,
        expand=True,
    )
    btn_stop = boton(
        texto=ft.Text("Fin Sesión", color=BLANCO),
        icono=ft.Icons.STOP,
        bgcolor=ROJO,
        expand=True,
    )

    btn_manual = boton(
        texto=ft.Text("Agregar sesión sin cronómetro", color=AZULHARRY),
        icono=ft.Icons.EDIT_NOTE,
        bgcolor=NARANJOHARRY,
        expand=True,
    )

    def _estado_botones() -> None:
        activa = ui.sesion_activa
        btn_inicio.visible = not activa
        btn_pausa.visible = activa
        btn_stop.visible = activa
        # seguridad: sin libro seleccionado no se puede iniciar
        btn_inicio.disabled = libro is None

        if ui.sesion_pausada:
            btn_pausa.content = contenido_boton(
                ft.Text("Reanudar"), ft.Icons.PLAY_ARROW
            )
        else:
            btn_pausa.content = contenido_boton(ft.Text("Pausa"), ft.Icons.PAUSE)
            # sin libro, o con una sesión en curso, no se puede agregar a mano
        btn_manual.disabled = libro is None or activa

    def refrescar() -> None:
        _estado_botones()
        reloj.value = ui.cronometro_texto()
        aviso.value = ui.mensaje
        ui.page.update()

    def tick() -> None:
        reloj.value = ui.cronometro_texto()
        reloj.update()

    def al_iniciar(e) -> None:
        ui.mostrar_dialogo(dialogo_pagina_inicial(ui, refrescar))

    def al_pausar(e) -> None:
        ui.alternar_pausa()
        refrescar()

    def al_detener(e) -> None:
        ui.mostrar_dialogo(dialogo_pagina_final(ui, refrescar))

    btn_inicio.on_click = al_iniciar
    btn_pausa.on_click = al_pausar
    btn_stop.on_click = al_detener
    btn_manual.on_click = lambda e: ui.abrir_dialogo("v16_sesion_manual")
    _estado_botones()
    ui.tick_cb = tick

    tarjeta_libro = tarjeta(
        texto(
            libro.titulo if libro else "Aún no tienes libros",
            18,
            negrita=True,
            centrado=True,
            color=AZULHARRY,
        ),
        bgcolor=BLANCO,
    )
    tarjeta_libro.alignment = ft.Alignment(0, 0)

    return ft.Column(
        [
            ft.Row(
                [
                    texto(
                        f"Hola {ui.usuario['apodo']}", 26, negrita=True, color=BLANCO
                    ),
                    ft.IconButton(
                        icon=ft.Icons.LOGOUT,
                        icon_color=ROJO,
                        tooltip="Cerrar sesión",
                        on_click=lambda e: ui.cerrar_sesion_usuario(),
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            tarjeta_libro,
            ft.Row(
                [
                    boton(
                        ft.Text("Cambiar Libro", color=AZULHARRY),
                        lambda e: ui.abrir_dialogo("v12_lista_biblioteca"),
                        icono=ft.Icons.MENU_BOOK,
                        expand=True,
                        bgcolor=NARANJOHARRY,
                    ),
                    boton(
                        ft.Text("Tus Grupos", color=AZULHARRY),
                        lambda e: ui.navegar("v05_ver_grupos"),
                        icono=ft.Icons.GROUP,
                        expand=True,
                        bgcolor=NARANJOHARRY,
                    ),
                ],
                spacing=8,
            ),
            ft.Container(height=30),
            ft.Row([btn_ojo], alignment=ft.MainAxisAlignment.CENTER),
            ft.Container(
                content=ft.Row([reloj, frase], alignment=ft.MainAxisAlignment.CENTER),
                height=90,
                alignment=ft.Alignment(0, 0),
            ),
            ft.Row([btn_inicio, btn_pausa, btn_stop], spacing=8),
            ft.Row([aviso], alignment=ft.MainAxisAlignment.CENTER),
            ft.Row([btn_manual], spacing=8),
        ],
        spacing=14,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )


# --------------------------------------------------------------------------
# Diálogos flotantes del cronómetro
# --------------------------------------------------------------------------
def _leer_pagina(campo: ft.TextField):
    try:
        return int((campo.value or "").strip())
    except ValueError:
        return None


def dialogo_pagina_inicial(ui, al_terminar) -> ft.AlertDialog:
    libro = ui.libro_activo
    campo = ft.TextField(
        label="Página en la que partes",
        value=str(ui.pagina_sugerida()),
        keyboard_type=ft.KeyboardType.NUMBER,
        autofocus=True,
        color=AZULHARRY,
    )
    error = ft.Text("", color=ROJO, size=12)

    def aceptar(e) -> None:
        pagina = _leer_pagina(campo)
        if pagina is None:
            error.value = "Ingresa un número entero."
        elif pagina < 0 or pagina > libro.total_paginas:
            error.value = f"La página debe estar entre 0 y {libro.total_paginas}."
        else:
            ui.cerrar_dialogo()
            ui.comenzar_sesion(pagina)
            al_terminar()
            return
        ui.page.update()

    def cancelar(e) -> None:
        ui.cerrar_dialogo()

    return ft.AlertDialog(
        modal=True,
        bgcolor=BLANCO,
        title=ft.Text(
            "Primera página de la sesión",
            color=AZULHARRY,
            weight=ft.FontWeight.BOLD,
            text_align=ft.TextAlign.CENTER,
        ),
        content=ft.Column([campo, error], tight=True),
        actions=[
            ft.Row(
                controls=[
                    boton(
                        texto=ft.Text("Cancelar", color=BLANCO),
                        on_click=cancelar,
                        bgcolor=ROJO,
                    ),
                    boton(
                        texto=ft.Text("Comenzar", color=AZULHARRY),
                        on_click=aceptar,
                        bgcolor=NARANJOHARRY,
                    ),
                ],
            )
        ],
    )


def dialogo_pagina_final(ui, al_terminar) -> ft.AlertDialog:
    sesion, libro = ui.sesion, ui.libro_activo

    # Se congela el tiempo mientras el usuario escribe la página final.
    estaba_leyendo = sesion.estado == EstadoSesion.LEYENDO
    if estaba_leyendo:
        sesion.pausar()

    campo = ft.TextField(
        label="Página",
        keyboard_type=ft.KeyboardType.NUMBER,
        autofocus=True,
        color=AZULHARRY,
    )
    nota, bloque_nota = campo_nota()
    error = ft.Text("", color=ROJO, size=12)

    def aceptar(e) -> None:
        pagina = _leer_pagina(campo)
        if pagina is None:
            error.value = "Ingresa un número entero."
        elif pagina < sesion.pagina_inicio or pagina > libro.total_paginas:
            error.value = f"La página debe estar entre {sesion.pagina_inicio} y {libro.total_paginas}."
        else:
            try:
                ui.finalizar_sesion(pagina, nota.value or "")
            except ValueError as ex:
                error.value = str(ex)
            else:
                ui.cerrar_dialogo()
                al_terminar()
                return
        ui.page.update()

    def cancelar(e) -> None:
        ui.cerrar_dialogo()
        if estaba_leyendo:
            sesion.reanudar()
        al_terminar()

    return ft.AlertDialog(
        modal=True,
        bgcolor=BLANCO,
        title=ft.Text(
            "Última página de la sesión",
            color=AZULHARRY,
            text_align=ft.TextAlign.CENTER,
            weight=ft.FontWeight.BOLD,
        ),
        content=ft.Column(
            [campo, bloque_nota, error],
            tight=True,
            width=300,
            scroll=ft.ScrollMode.AUTO,
        ),
        actions=[
            ft.Row(
                controls=[
                    boton(
                        texto=ft.Text("Cancelar", color=BLANCO),
                        on_click=cancelar,
                        bgcolor=ROJO,
                    ),
                    boton(
                        texto=ft.Text("Guardar", color=AZULHARRY),
                        on_click=aceptar,
                        bgcolor=NARANJOHARRY,
                        expand=True,
                    ),
                ],
            )
        ],
    )
