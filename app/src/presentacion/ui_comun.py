"""Componentes y colores compartidos por todas las vistas de LeerJuntos."""

import flet as ft

VERDEHARRY = "#118d42"
NARANJOHARRY = "#D59304"
AZULHARRY = "#09031D"
AZUL = "#1565C0"
ROJO = "#C62828"
NEGRO = "#000000"
BLANCO = "#FFFFFF"
GRIS_CLARO = "#F2F2F2"
GRIS_BARRA = "#D0D0D0"

# En Flet 1.x el botón se llama Button; en versiones anteriores, ElevatedButton.
_ClaseBoton = getattr(ft, "Button", None) or ft.ElevatedButton


def contenido_boton(texto: ft.Text, icono=None, tam: int = 14) -> ft.Control:
    """Contenido (icono + texto en blanco) de un botón."""
    hijos = []
    if icono:
        hijos.append(ft.Icon(icono, color=AZULHARRY, size=tam + 4))
    hijos.append(texto)  # (ft.Text(texto, color=BLANCO, size=tam))
    return ft.Row(
        hijos,
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=6,
        tight=True,
    )


def boton(
    texto: ft.Text,
    on_click=None,
    # rojo: bool = False,
    icono=None,
    disabled: bool = False,
    expand: bool = False,
    tam: int = 14,
    bgcolor=None,
    color=None,
    height=None,
):
    """Botón estándar: azul con texto blanco, o rojo para acciones críticas."""
    return _ClaseBoton(
        content=contenido_boton(texto, icono, tam),
        bgcolor=bgcolor,  # if rojo else AZUL,
        color=color,
        on_click=on_click,
        disabled=disabled,
        expand=expand,
        height=height,
    )


def texto(
    valor: str, tam: int = 14, negrita: bool = False, centrado: bool = False, color=None
):
    return ft.Text(
        valor,
        size=tam,
        color=color,
        weight=ft.FontWeight.BOLD if negrita else None,
        text_align=ft.TextAlign.CENTER if centrado else None,
    )


def tarjeta(
    contenido, ancho=None, alto=None, on_click=None, expand=False, bgcolor=None
):
    return ft.Container(
        content=contenido,
        bgcolor=bgcolor,  # "#0B0B36",
        border_radius=12,
        padding=14,
        width=ancho,
        height=alto,
        on_click=on_click,
        expand=expand,
    )


def tarjeta_estadistica(titulo: str, valor: str, detalle: str = "", cuadrada=True):
    """Tarjeta blanca con todo el texto en AZULHARRY."""
    hijos = [
        texto(titulo, 12, color=AZULHARRY),
        texto(valor, 22, negrita=True, color=AZULHARRY),
    ]
    if detalle:
        hijos.append(texto(detalle, 11, color=AZULHARRY))

    contenido = ft.Column(
        hijos,
        spacing=6,
        alignment=ft.MainAxisAlignment.CENTER,
        horizontal_alignment=ft.CrossAxisAlignment.START,
    )
    if cuadrada:
        return tarjeta(contenido, ancho=170, alto=170, bgcolor=BLANCO)
    return tarjeta(contenido, bgcolor=BLANCO)


def encabezado(titulo: str, on_volver) -> ft.Row:
    return ft.Row(
        [
            ft.IconButton(
                icon=ft.Icons.ARROW_BACK,
                icon_color=AZULHARRY,
                tooltip="Volver",
                on_click=on_volver,
            ),
            texto(titulo, 22, negrita=True, color=AZULHARRY),
        ],
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )


def fmt_minutos(minutos: float) -> str:
    total = round(minutos)
    horas, mins = divmod(total, 60)
    if horas:
        return f"{horas} h {mins} min"
    return f"{round(minutos, 1)} min"


def fmt_fecha_hora(fecha) -> str:
    """datetime con zona -> 'dd-mm-aaaa hh:mm' en la hora local del equipo; '—' si no hay."""
    if fecha is None:
        return "—"
    return fecha.astimezone().strftime("%d-%m-%Y %H:%M")
