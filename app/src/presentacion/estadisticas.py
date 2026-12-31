"""
Contenido de las vistas de estadísticas, reutilizable para el usuario y sus amigos.

  * contenido_estadistica_libro   -> vistas 03 (propia) y 08 (libro de un amigo)
  * contenido_estadistica_usuario -> vistas 04 (propia) y 07 (amigo)
"""

import base64
from datetime import UTC, datetime
from io import BytesIO
from math import ceil

import flet as ft
from dominio.calcular_proyecciones import CalculadorProyecciones
from dominio.models_posicion import PosicionDeLectura, UnidadPosicion
from dominio.models_sesion import EstadoSesion
from dominio.servicio_metricas_genero import ServicioMetricasGenero
from dominio.servicio_metricaspersonal import ServicioMetricasPersonal

from presentacion.ui_comun import (
    AZULHARRY,
    BLANCO,
    GRIS_BARRA,
    ROJO,
    encabezado,
    fmt_minutos,
    fmt_posicion,
    imagen_base64,
    portada_libro,
    tarjeta,
    tarjeta_estadistica,
    texto,
)

FONDO = GRIS_BARRA


# --------------------------------------------------------------------------
# Libro
# --------------------------------------------------------------------------
def _ajuste_lineal(pares):
    """Mínimos cuadrados y = m*x + b. Devuelve None si no hay suficientes datos."""
    n = len(pares)
    if n < 2:
        return None
    xs = [p[0] for p in pares]
    ys = [p[1] for p in pares]
    mx, my = sum(xs) / n, sum(ys) / n
    var = sum((x - mx) ** 2 for x in xs)
    if var == 0:
        return None
    m = sum((x - mx) * (y - my) for x, y in pares) / var
    return m, my - m * mx


def _grafico_base64(pares) -> str:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(6, 4), dpi=110)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    xs = [p[0] for p in pares]
    ys = [p[1] for p in pares]
    ax.scatter(xs, ys, color=AZULHARRY, zorder=3, label="Sesiones")

    ajuste = _ajuste_lineal(pares)
    if ajuste:
        m, b = ajuste
        x0, x1 = 0, max(xs)
        ax.plot(
            [x0, x1],
            [m * x0 + b, m * x1 + b],
            color="black",
            linewidth=1.5,
            label="Ajuste lineal",
        )

    ax.set_xlabel("Tiempo acumulado (min)", color="black")
    ax.set_ylabel("Página", color="black")
    ax.tick_params(colors="black")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()

    buffer = BytesIO()
    fig.savefig(buffer, format="png")
    plt.close(fig)
    return base64.b64encode(buffer.getvalue()).decode("ascii")


"""
def _imagen(png_b64: str) -> ft.Image:
    # Flet 1.x acepta base64 en `src`; versiones previas usan `src_base64`.
    if "src_base64" in inspect.signature(ft.Image.__init__).parameters:
        return ft.Image(src_base64=png_b64, width=400, height=270)
    return ft.Image(src=png_b64, width=400, height=270)
"""

# -------------------------Nueva info-----------------------------------


def _tabla_sesiones(ui, sesiones, descartable: bool = False) -> ft.Control:
    """Tarjeta con la tabla de sesiones del libro y una fila de totales.
    Con `descartable` agrega una columna con el botón para descartar cada sesión."""
    ordenadas = sorted(
        sesiones,
        key=lambda s: s.inicio_utc or datetime.min.replace(tzinfo=UTC),
    )
    # flex por columna: N°, Día, Hora, Duración, Págs (+ acción)
    anchos = [1, 3, 2, 3, 2] + ([1] if descartable else [])

    def fila(celdas, negrita=False, accion=None) -> ft.Row:
        celdas = list(celdas)
        if descartable:
            celdas.append(accion if accion is not None else "")
        controles = []
        for c, w in zip(celdas, anchos):
            contenido = (
                c
                if isinstance(c, ft.Control)
                else texto(str(c), 12, negrita=negrita, color=AZULHARRY)
            )
            controles.append(ft.Container(content=contenido, expand=w))
        return ft.Row(
            controles, spacing=4, vertical_alignment=ft.CrossAxisAlignment.CENTER
        )

    def boton_descartar(sesion) -> ft.IconButton:
        def al_pulsar(e) -> None:
            if ui.puede_modificar_biblioteca():
                ui.abrir_dialogo("v19_descartar_sesion", sesion=sesion)

        return ft.IconButton(
            icon=ft.Icons.DELETE,
            icon_color=ROJO,
            icon_size=18,
            padding=0,
            tooltip="Descartar sesión",
            on_click=al_pulsar,
        )

    filas = [
        texto("Sesiones de lectura", 16, negrita=True, color=AZULHARRY),
        fila(["N°", "Día", "Hora", "Duración", "Págs"], negrita=True),
        ft.Divider(height=1, color=GRIS_BARRA),
    ]

    total_min = 0.0
    total_pag = 0
    for i, s in enumerate(ordenadas, 1):
        minutos = s.calcular_minutos_netos()
        paginas = s.calcular_paginas_leidas()
        total_min += minutos
        total_pag += paginas
        # inicio_utc está en UTC: se muestra en la hora local del equipo
        local = s.inicio_utc.astimezone() if s.inicio_utc else None
        filas.append(
            fila(
                [
                    i,
                    local.strftime("%d-%m-%Y") if local else "—",
                    local.strftime("%H:%M") if local else "—",
                    fmt_minutos(minutos),
                    paginas,
                ],
                accion=boton_descartar(s) if descartable else None,
            )
        )

    filas.append(ft.Divider(height=1, color=GRIS_BARRA))
    filas.append(texto("Totales", 12, negrita=True, color=AZULHARRY))
    filas.append(
        fila([len(ordenadas), "", "", fmt_minutos(total_min), total_pag], True)
    )

    return ft.Row([tarjeta(ft.Column(filas, spacing=6), bgcolor=BLANCO, expand=True)])


def _tarjeta_notas(ui, libro, sesiones) -> ft.Control:
    """Notas privadas del libro, plegadas, de la sesión más antigua a la más reciente."""

    def plegable(nota, sesion) -> ft.ExpansionTile:
        fecha = (
            sesion.inicio_utc.astimezone().strftime("%d-%m-%Y")
            if sesion.inicio_utc
            else "—"
        )
        posicion = PosicionDeLectura(
            sesion.pagina_fin, UnidadPosicion.PAGINA, libro.total_paginas
        )
        acciones = ft.Row(
            [
                ft.IconButton(
                    icon=ft.Icons.EDIT,
                    icon_color=AZULHARRY,
                    tooltip="Editar nota",
                    on_click=lambda e: ui.abrir_dialogo("v20_editar_nota", nota=nota),
                ),
                ft.IconButton(
                    icon=ft.Icons.DELETE,
                    icon_color=ROJO,
                    tooltip="Borrar nota",
                    on_click=lambda e: ui.abrir_dialogo("v21_eliminar_nota", nota=nota),
                ),
            ],
            alignment=ft.MainAxisAlignment.END,
        )
        return ft.ExpansionTile(
            title=texto(fecha, 13, negrita=True, color=AZULHARRY),
            subtitle=texto(fmt_posicion(posicion), 12, color=AZULHARRY),
            controls=[
                ft.Row([ft.Text(nota.texto, size=13, color=AZULHARRY, expand=True)]),
                acciones,
            ],
            controls_padding=8,
            icon_color=AZULHARRY,
            collapsed_icon_color=AZULHARRY,
        )

    pares = ui.servicio_notas.obtener_notas_con_sesion(libro.id_libro, sesiones)
    filas = [texto("Notas", 16, negrita=True, color=AZULHARRY)]
    if not pares:
        filas.append(texto("Aún no hay notas para este libro.", 12, color=AZULHARRY))
    filas.extend(plegable(n, s) for n, s in pares)
    return ft.Row([tarjeta(ft.Column(filas, spacing=6), bgcolor=BLANCO, expand=True)])


def _tarjeta_proyeccion(ppm: float, paginas_faltantes: int) -> ft.Control:
    """Tarjeta con deslizador (minutos de lectura al día) y días estimados para terminar."""
    minutos_ini = 30

    txt_minutos = texto("", 15, negrita=True, color=AZULHARRY)
    txt_dias = texto("", 34, negrita=True, color=AZULHARRY)
    txt_calculo = texto("", 12, color=AZULHARRY)

    def refrescar(minutos: int) -> None:
        h, m = divmod(minutos, 60)
        txt_minutos.value = f"{minutos} min" + (f"  ({h} h {m} min)" if h else "")

        if paginas_faltantes <= 0:
            txt_dias.value = "0"
            txt_calculo.value = "Libro completado: no quedan páginas por leer."
        elif ppm <= 0:
            txt_dias.value = "—"
            txt_calculo.value = (
                "Aún no hay datos de velocidad: registra al menos una sesión."
            )
        else:
            paginas_dia = ppm * minutos
            dias_exactos = paginas_faltantes / paginas_dia
            dias = ceil(dias_exactos)
            txt_dias.value = str(dias)
            txt_calculo.value = (
                f"= {paginas_faltantes} ÷ ({ppm} × {minutos})\n"
                f"= {paginas_faltantes} ÷ {paginas_dia:.1f} = {dias_exactos:.1f} → {dias} días"
            )

    deslizador = ft.Slider(
        min=10,
        max=180,
        divisions=34,  # pasos de 5 minutos
        value=minutos_ini,
        active_color=AZULHARRY,
        thumb_color=AZULHARRY,
        inactive_color=GRIS_BARRA,
    )

    contenido = ft.Column(
        [
            texto("Minutos de lectura al día", 12, color=AZULHARRY),
            txt_minutos,
            deslizador,
            ft.Divider(height=1, color=GRIS_BARRA),
            texto("Días para terminar", 12, color=AZULHARRY),
            txt_dias,
            texto(
                "Días = págs faltantes ÷ (velocidad × minutos al día)",
                12,
                negrita=True,
                color=AZULHARRY,
            ),
            txt_calculo,
        ],
        spacing=6,
    )
    raiz = tarjeta(contenido, bgcolor=BLANCO, expand=True)

    def al_cambiar(e) -> None:
        refrescar(round(e.control.value))
        raiz.update()

    deslizador.on_change = al_cambiar
    refrescar(minutos_ini)
    return ft.Row([raiz])


# --------------------------------------------------------------


def contenido_estadistica_libro(
    ui, libro, on_volver, subtitulo: str = "", descartable: bool = False
) -> ft.Control:
    sesiones = [
        s
        for s in ui.repo_sesiones.obtener_sesiones(libro.id_libro)
        if s.estado in (EstadoSesion.FINALIZADA, EstadoSesion.GUARDADA)
        and s.pagina_fin is not None
    ]
    pares = CalculadorProyecciones.obtener_pares_ordenados(sesiones)
    pagina_actual = max((s.pagina_fin for s in sesiones), default=0)

    if pares:
        try:
            grafico = imagen_base64(_grafico_base64(pares), width=400, height=270)
        except ImportError:
            grafico = texto("Falta matplotlib: pip install matplotlib", color=AZULHARRY)
        nota = (
            texto("El ajuste lineal necesita al menos 2 sesiones.", 12, color=AZULHARRY)
            if len(pares) < 2
            else ft.Container()
        )
    else:
        grafico = texto(
            "Aún no hay sesiones registradas para este libro.", color=AZULHARRY
        )
        nota = ft.Container()

    n = len(sesiones)
    total_pag = sum(s.calcular_paginas_leidas() for s in sesiones)
    total_min = sum(s.calcular_minutos_netos() for s in sesiones)
    ppm = round(total_pag / total_min, 2) if total_min > 0 else 0.0
    prom_pag = round(total_pag / n, 1) if n else 0
    prom_min = total_min / n if n else 0.0
    pct = libro.calcular_porcentaje_avance(pagina_actual)

    proy = CalculadorProyecciones.estimar_tiempo_restante(
        libro, sesiones, pagina_actual
    )
    fecha = "Completado" if proy["completado"] else (proy["fecha_estimada_fin"] or "—")

    # --------------------Nueva info----------------------------------------------

    paginas_faltantes = max(libro.total_paginas - pagina_actual, 0)
    if paginas_faltantes == 0:
        tiempo_restante, sesiones_faltantes = "Completado", "0"
    else:
        tiempo_restante = fmt_minutos(paginas_faltantes / ppm) if ppm > 0 else "—"
        sesiones_faltantes = (
            str(round(paginas_faltantes / prom_pag, 1)) if prom_pag > 0 else "—"
        )

    # -----------------------------------------------------------------------

    tarjetas = [
        tarjeta_estadistica(
            "Hojas leídas",
            f"{pct}%",
            f"Pág. {pagina_actual} de {libro.total_paginas}",
        ),
        tarjeta_estadistica(
            "Velocidad lectora", f"{ppm} pág/min", "Páginas leídas / tiempo total"
        ),
        tarjeta_estadistica(
            "Promedio por sesión",
            f"{prom_pag} págs",
            f"{fmt_minutos(prom_min)} por sesión",
        ),
        tarjeta_estadistica("Fecha estimada de término", fecha),
        tarjeta_estadistica(
            "Tiempo restante",
            tiempo_restante,
            "Págs faltantes / velocidad lectora",
        ),
        tarjeta_estadistica(
            "Sesiones faltantes",
            sesiones_faltantes,
            "Págs faltantes / págs por sesión",
        ),
    ]

    centro = ft.MainAxisAlignment.CENTER

    filas_tarjetas = [
        ft.Row(tarjetas[i : i + 2], alignment=centro)
        for i in range(0, len(tarjetas), 2)
    ]

    return ft.Column(
        [
            encabezado("Estadísticas", on_volver),
            ft.Row(
                [
                    portada_libro(ui, libro, 64, 96),
                    ft.Column(
                        [
                            texto(libro.titulo, 18, negrita=True, color=AZULHARRY),
                            texto(subtitulo, 12, color=AZULHARRY)
                            if subtitulo
                            else ft.Container(),
                        ],
                        spacing=4,
                        expand=True,
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            ft.Row([grafico], alignment=centro),
            nota,
            *filas_tarjetas,
            texto("Estimar proyección", 18, negrita=True, color=AZULHARRY),
            _tarjeta_proyeccion(ppm, paginas_faltantes),
            _tabla_sesiones(ui, sesiones, descartable),
            # Las notas son privadas: solo en mis libros (vista 03), no en la 08
            _tarjeta_notas(ui, libro, sesiones) if descartable else ft.Container(),
        ],
        spacing=12,
    )


# --------------------------------------------------------------------------
# Usuario
# --------------------------------------------------------------------------
def contenido_estadistica_usuario(
    ui, usuario_id: str, titulo: str, on_volver
) -> ft.Control:
    libros = ui.controlador.obtener_biblioteca(usuario_id)
    todas = []
    for libro in libros:
        todas.extend(ui.repo_sesiones.obtener_sesiones(libro.id_libro))

    ahora = datetime.now(UTC)
    acum = ServicioMetricasPersonal.calcular_acumulado_anual(todas, libros, ahora.year)

    sesiones_anio = [
        s for s in todas if s.inicio_utc and s.inicio_utc.year == ahora.year
    ]
    n = acum["total_sesiones_anual"]
    minutos = sum(s.calcular_minutos_netos() for s in sesiones_anio)
    paginas = sum(s.calcular_paginas_leidas() for s in sesiones_anio)

    prom_mes = round(n / ahora.month, 1)  # sesiones / meses transcurridos del año
    prom_duracion = minutos / n if n else 0.0
    ppm = round(paginas / minutos, 2) if minutos > 0 else 0.0

    tarjetas = [
        tarjeta_estadistica("Total de sesiones del año", str(n), cuadrada=False),
        tarjeta_estadistica(
            "Promedio de sesiones al mes", str(prom_mes), cuadrada=False
        ),
        tarjeta_estadistica(
            "Tiempo de lectura acumulado anual",
            f"{acum['horas_leidas_anual']} h",
            cuadrada=False,
        ),
        tarjeta_estadistica(
            "Duración promedio de sesión", fmt_minutos(prom_duracion), cuadrada=False
        ),
        tarjeta_estadistica(
            "Libros completados al 100%",
            str(acum["libros_terminados_anual"]),
            cuadrada=False,
        ),
        tarjeta_estadistica(
            "Velocidad de lectura promedio", f"{ppm} pág/min", cuadrada=False
        ),
    ]

    # --- Estadísticas por género (año en curso) ---
    por_genero = ServicioMetricasGenero.calcular_por_genero(todas, libros, ahora.year)
    bloque_genero = [
        texto("Estadísticas por género", 18, negrita=True, color=AZULHARRY)
    ]
    if not por_genero:
        bloque_genero.append(
            texto("Aún no hay sesiones registradas este año.", 12, color=AZULHARRY)
        )
    for g in por_genero:
        bloque_genero.append(texto(g["genero"], 15, negrita=True, color=AZULHARRY))
        bloque_genero.extend(
            [
                tarjeta_estadistica(
                    "Velocidad lectora",
                    f"{g['velocidad_ppm']} pág/min",
                    cuadrada=False,
                ),
                tarjeta_estadistica(
                    "Promedio de páginas por sesión",
                    f"{g['promedio_paginas_sesion']} págs",
                    f"{g['total_sesiones']} sesiones totales",
                    cuadrada=False,
                ),
                tarjeta_estadistica(
                    "Tiempo total dedicado",
                    fmt_minutos(g["minutos_totales"]),
                    cuadrada=False,
                ),
            ]
        )

    return ft.Column(
        [encabezado(titulo, on_volver), *tarjetas, *bloque_genero],
        spacing=10,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )
