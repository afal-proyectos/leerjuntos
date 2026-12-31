"""Componentes y colores compartidos por todas las vistas de LeerJuntos."""

import base64
import inspect

import flet as ft
from dominio.models_nota import MAX_CARACTERES_NOTA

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


def fmt_posicion(posicion) -> str:
    """Posición en páginas -> 'Pág. 120 de 400 · 30 %'."""
    return (
        f"Pág. {posicion.valor} de {posicion.total} · "
        f"{posicion.como_porcentaje():.0f} %"
    )


def fmt_fecha_hora(fecha) -> str:
    """datetime con zona -> 'dd-mm-aaaa hh:mm' en la hora local del equipo; '—' si no hay."""
    if fecha is None:
        return "—"
    return fecha.astimezone().strftime("%d-%m-%Y %H:%M")


def imagen_base64(b64: str, **opciones) -> ft.Image:
    """Crea una imagen desde base64 (Flet 1.x usa `src`; versiones previas, `src_base64`)."""
    if "src_base64" in inspect.signature(ft.Image.__init__).parameters:
        return ft.Image(src_base64=b64, **opciones)
    return ft.Image(src=b64, **opciones)


def _imagen_desde_archivo(ruta: str, ancho: int, alto: int) -> ft.Control | None:
    """Imagen de un archivo local. Va en base64 para que funcione igual en escritorio y web."""
    try:
        with open(ruta, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
    except OSError:
        return None
    ajuste = getattr(ft, "BoxFit", None) or ft.ImageFit  # Flet 1.x / anteriores
    extra = dict(width=ancho, height=alto, fit=ajuste.COVER, border_radius=6)
    return imagen_base64(b64, **extra)


def portada_libro(ui, libro, ancho: int = 48, alto: int = 72) -> ft.Control:
    """Portada del libro: la imagen guardada si existe; si no, un marcador del mismo
    tamaño. Si el libro tiene URL pero no imagen, se pide la descarga en segundo plano
    y la imagen aparece sola al terminar."""
    marco = ft.Container(
        width=ancho, height=alto, border_radius=6, alignment=ft.Alignment(0, 0)
    )

    def poner(ruta: str | None) -> None:
        imagen = _imagen_desde_archivo(ruta, ancho, alto) if ruta else None
        if imagen is not None:
            marco.content, marco.bgcolor = imagen, None
        else:
            marco.content = ft.Icon(
                ft.Icons.MENU_BOOK, color=AZULHARRY, size=min(ancho, alto) // 2
            )
            marco.bgcolor = GRIS_BARRA

    def al_descargar(ruta: str | None) -> None:
        if not ruta:
            return
        poner(ruta)
        try:
            marco.update()
        except Exception:  # noqa: BLE001 - la vista pudo cambiar mientras se descargaba
            pass

    ruta = ui.portadas.ruta(libro)
    poner(ruta)
    if not ruta and libro.portada_url:
        ui.portadas.pedir(libro, al_descargar)
    return marco


def campo_nota() -> tuple[ft.TextField, ft.Control]:
    """Campo opcional de la nota de sesión: (campo, bloque con su leyenda)."""
    campo = ft.TextField(
        label="Nota de la sesión (opcional)",
        multiline=True,
        min_lines=2,
        max_lines=4,
        max_length=MAX_CARACTERES_NOTA,
        color=AZULHARRY,
    )
    leyenda = texto("Solo tú puedes verla", 11, color=AZULHARRY)
    return campo, ft.Column([campo, leyenda], spacing=2, tight=True)
