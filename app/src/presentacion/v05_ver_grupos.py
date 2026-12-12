"""Vista 05 - Mis grupos de lectura. Crear (14) y unirse (15) son diálogos flotantes."""

import flet as ft

from presentacion.ui_comun import (
    AZULHARRY,
    BLANCO,
    GRIS_BARRA,
    NARANJOHARRY,
    VERDEHARRY,
    boton,
    encabezado,
    tarjeta,
    texto,
)

FONDO = GRIS_BARRA


def construir(ui) -> ft.Control:
    volver = lambda e: ui.navegar("v01_inicio")
    if ui.gestor_grupos is None:
        return ft.Column(
            [
                encabezado("Mis grupos", volver),
                texto("Los grupos aún no están conectados."),
            ]
        )

    yo = ui.usuario["id_usuario"]
    grupos = ui.gestor_grupos.repo_grupos.obtener_grupos_usuario(yo)

    filas = [
        encabezado("Mis grupos", volver),
        ft.Row(
            [
                boton(
                    texto=ft.Text("Crear grupo", color=AZULHARRY),
                    on_click=lambda e: ui.abrir_dialogo("v14_crear_grupos"),
                    icono=ft.Icons.ADD,
                    expand=True,
                    bgcolor=NARANJOHARRY,
                ),
                boton(
                    texto=ft.Text("Unirse", color=AZULHARRY),
                    on_click=lambda e: ui.abrir_dialogo("v15_unirse_grupos"),
                    icono=ft.Icons.VPN_KEY,
                    expand=True,
                    bgcolor=NARANJOHARRY,
                ),
            ],
            spacing=8,
        ),
    ]

    if not grupos:
        filas.append(texto("No perteneces a ningún grupo aún.", color=AZULHARRY))

    for g in grupos:
        rol = "Moderador" if g.admin_id == yo else "Miembro"
        contenido = ft.Column(
            [
                texto(g.nombre, 17, negrita=True, color=AZULHARRY),
                texto(
                    f"{rol} · Código de acceso: {g.codigo_acceso}", 12, color=AZULHARRY
                ),
                ft.Row(
                    [
                        boton(
                            texto=ft.Text("Lecturas", color=AZULHARRY),
                            on_click=lambda e, g=g: ui.navegar(
                                "v06_ver_estadisticas_grupo", grupo=g
                            ),
                            icono=ft.Icons.PEOPLE,
                            expand=True,
                            tam=13,
                            bgcolor=NARANJOHARRY,
                        ),
                        boton(
                            texto=ft.Text("Chat", color=AZULHARRY),
                            on_click=lambda e, g=g: ui.navegar(
                                "v09_chat_grupo", grupo=g
                            ),
                            icono=ft.Icons.CHAT,
                            expand=True,
                            tam=13,
                            bgcolor=VERDEHARRY,
                        ),
                    ],
                    spacing=8,
                ),
            ],
            spacing=8,
        )
        filas.append(tarjeta(contenido, bgcolor=BLANCO))

    return ft.Column(
        filas, spacing=10, horizontal_alignment=ft.CrossAxisAlignment.STRETCH
    )
