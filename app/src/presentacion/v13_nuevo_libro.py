"""Diálogo 13 - Registrar un libro nuevo (buscándolo en el catálogo o a mano)."""

import threading

import flet as ft
from dominio.puertos.catalogo_libros import CatalogoNoDisponible

from presentacion.ui_comun import (
    AZULHARRY,
    BLANCO,
    GRIS_CLARO,
    NARANJOHARRY,
    ROJO,
    boton,
    texto,
)

MENSAJE_CATALOGO = "No se pudo consultar el catálogo; puedes ingresar el libro a mano."


def crear_dialogo(ui) -> ft.AlertDialog:
    # abierto: evita tocar controles de un diálogo ya cerrado desde el hilo de búsqueda
    estado = {"abierto": True, "buscando": False, "portada_url": ""}

    # --- Búsqueda en el catálogo ---
    busqueda = ft.TextField(
        label="Buscar por título o autor",
        autofocus=True,
        color=AZULHARRY,
        expand=True,
    )
    anillo = ft.ProgressRing(width=18, height=18, stroke_width=2, visible=False)
    aviso = ft.Text("", size=12, color=AZULHARRY)
    resultados = ft.Column(
        spacing=6, scroll=ft.ScrollMode.AUTO, height=170, visible=False
    )

    # --- Formulario manual (siempre disponible) ---
    titulo = ft.TextField(label="Título", color=AZULHARRY)
    autor = ft.TextField(label="Autor", color=AZULHARRY)
    genero = ft.TextField(label="Género literario", color=AZULHARRY)
    paginas = ft.TextField(
        label="Total de páginas", keyboard_type=ft.KeyboardType.NUMBER, color=AZULHARRY
    )
    error = ft.Text("", color=ROJO, size=12)

    def actualizar() -> None:
        if not estado["abierto"]:
            return
        try:
            ui.page.update()
        except Exception:  # noqa: BLE001 - el diálogo pudo cerrarse mientras tanto
            pass

    def poner_buscando(buscando: bool) -> None:
        estado["buscando"] = buscando
        btn_buscar.disabled = buscando
        busqueda.disabled = buscando
        anillo.visible = buscando

    def elegir(dato) -> None:
        """Precarga el formulario; todo sigue siendo editable antes de guardar."""
        titulo.value = dato.titulo
        autor.value = dato.autor
        paginas.value = str(dato.total_paginas) if dato.total_paginas else ""
        estado["portada_url"] = dato.portada_url or ""
        faltan = [
            nombre
            for nombre, valor in (
                ("el autor", dato.autor),
                ("el total de páginas", dato.total_paginas),
            )
            if not valor
        ]
        aviso.value = (
            f"Datos cargados. Completa {' y '.join(faltan)}."
            if faltan
            else "Datos cargados. Revísalos antes de guardar."
        )
        resultados.visible = False
        error.value = ""
        actualizar()

    def fila_resultado(dato) -> ft.Control:
        partes = [dato.autor or "Autor desconocido"]
        if dato.total_paginas:
            partes.append(f"{dato.total_paginas} págs")
        return ft.Container(
            content=ft.Column(
                [
                    texto(dato.titulo, 13, negrita=True, color=AZULHARRY),
                    texto(" · ".join(partes), 11, color=AZULHARRY),
                ],
                spacing=2,
            ),
            padding=8,
            border_radius=8,
            bgcolor=GRIS_CLARO,
            on_click=lambda e, d=dato: elegir(d),
        )

    def terminar_busqueda(datos, consulta: str, mensaje_error: str) -> None:
        poner_buscando(False)
        if mensaje_error:
            aviso.value = mensaje_error
            resultados.visible = False
        elif not datos:
            aviso.value = (
                f"Sin resultados para «{consulta}». Puedes ingresar el libro a mano."
            )
            resultados.visible = False
        else:
            aviso.value = f"{len(datos)} resultado(s). Elige uno para cargar sus datos."
            resultados.controls = [fila_resultado(d) for d in datos]
            resultados.visible = True
        actualizar()

    def trabajo(consulta: str) -> None:
        """Corre en un hilo aparte: la ventana no se congela mientras se consulta."""
        datos, mensaje = [], ""
        try:
            datos = ui.catalogo.buscar(consulta)
        except CatalogoNoDisponible as ex:
            mensaje = str(ex)
        except Exception:  # noqa: BLE001 - nada debe dejar la búsqueda "colgada"
            mensaje = MENSAJE_CATALOGO
        if estado["abierto"]:
            terminar_busqueda(datos, consulta, mensaje)

    def buscar(e) -> None:
        if estado["buscando"]:
            return
        consulta = (busqueda.value or "").strip()
        if not consulta:
            aviso.value = "Escribe un título o autor para buscar."
            actualizar()
            return
        aviso.value = "Buscando…"
        resultados.visible = False
        poner_buscando(True)
        actualizar()
        threading.Thread(target=trabajo, args=(consulta,), daemon=True).start()

    btn_buscar = boton(ft.Text("Buscar", color=AZULHARRY), buscar, bgcolor=NARANJOHARRY)
    busqueda.on_submit = buscar

    # --- Acciones ---
    def mostrar_error(mensaje: str) -> None:
        error.value = mensaje
        actualizar()

    def cancelar(e) -> None:
        estado["abierto"] = False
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
            libro = ui.controlador.registrar_libro(
                usuario_id=ui.usuario["id_usuario"],
                titulo=titulo.value.strip(),
                autor=autor.value.strip(),
                genero=(genero.value or "").strip(),
                total_paginas=total,
                portada_url=estado["portada_url"],
            )
        except ValueError as ex:  # "páginas <= 0" del modelo Libro
            mostrar_error(str(ex))
            return
        if libro.portada_url:
            ui.portadas.pedir(
                libro
            )  # en segundo plano; si falla, el libro ya está guardado

        estado["abierto"] = False
        if ui.libro_activo is None:
            ui.libro_activo = libro
        ui.cerrar_dialogo()
        ui.refrescar_vista()

    return ft.AlertDialog(
        modal=True,
        bgcolor=BLANCO,
        title=ft.Text(
            "Nuevo libro",
            color=AZULHARRY,
            text_align=ft.TextAlign.CENTER,
            weight=ft.FontWeight.BOLD,
        ),
        content=ft.Column(
            [
                ft.Row([busqueda, btn_buscar]),
                ft.Row([anillo, ft.Container(content=aviso, expand=True)]),
                resultados,
                ft.Divider(height=1),
                texto("O ingresa los datos a mano", 12, color=AZULHARRY),
                titulo,
                autor,
                genero,
                paginas,
                error,
            ],
            tight=True,
            width=340,
            spacing=8,
            scroll=ft.ScrollMode.AUTO,
        ),
        actions=[
            boton(ft.Text("Cancelar", color=BLANCO), cancelar, bgcolor=ROJO),
            boton(ft.Text("Guardar", color=AZULHARRY), guardar, bgcolor=NARANJOHARRY),
        ],
    )
