import threading

from dominio.models_libro import Libro
from dominio.puertos.almacen_portadas import AlmacenPortadas
from presentacion.cargador_portadas import CargadorPortadas


class AlmacenFalso(AlmacenPortadas):
    def __init__(self, falla=False, espera=None):
        self.archivos, self.descargas = {}, []
        self.falla, self.espera = falla, espera

    def guardar(self, id_libro, url):
        if self.espera:
            self.espera.wait(2)
        self.descargas.append((id_libro, url))
        if self.falla:
            return None
        self.archivos[id_libro] = f"/p/{id_libro}.jpg"
        return self.archivos[id_libro]

    def obtener(self, id_libro):
        return self.archivos.get(id_libro)

    def quitar(self, id_libro):
        self.archivos.pop(id_libro, None)


def libro(url="https://x.cl/a.jpg"):
    return Libro(
        usuario_id="u1",
        titulo="T",
        autor="A",
        genero="",
        total_paginas=10,
        id_libro="l1",
        portada_url=url,
    )


def test_descarga_en_segundo_plano_avisa_y_deja_la_ruta_disponible():
    cargador = CargadorPortadas(AlmacenFalso())
    avisos = []

    cargador.pedir(libro(), avisos.append)
    cargador.esperar()

    assert avisos == ["/p/l1.jpg"]
    assert cargador.ruta(libro()) == "/p/l1.jpg"


def test_un_libro_sin_url_no_descarga_ni_tiene_ruta():
    almacen = AlmacenFalso()
    cargador = CargadorPortadas(almacen)

    cargador.pedir(libro(url=""))
    cargador.esperar()

    assert almacen.descargas == []
    assert cargador.ruta(libro(url="")) is None


def test_si_falla_avisa_con_none_y_no_reintenta_en_la_misma_ejecucion():
    almacen = AlmacenFalso(falla=True)
    cargador = CargadorPortadas(almacen)
    avisos = []

    cargador.pedir(libro(), avisos.append)
    cargador.esperar()
    cargador.pedir(libro(), avisos.append)
    cargador.esperar()

    assert avisos == [None]
    assert len(almacen.descargas) == 1


def test_pedidos_repetidos_descargan_una_vez_y_avisan_a_todos():
    espera = threading.Event()
    almacen = AlmacenFalso(espera=espera)
    cargador = CargadorPortadas(almacen)
    a, b = [], []

    cargador.pedir(libro(), a.append)
    cargador.pedir(libro(), b.append)
    espera.set()
    cargador.esperar()

    assert len(almacen.descargas) == 1
    assert a == b == ["/p/l1.jpg"]


def test_cambiar_la_url_quita_la_imagen_vieja_y_pide_la_nueva():
    almacen = AlmacenFalso()
    cargador = CargadorPortadas(almacen)
    cargador.pedir(libro("https://x.cl/a.jpg"))
    cargador.esperar()

    cargador.portada_cambio("https://x.cl/a.jpg", libro("https://x.cl/b.jpg"))
    cargador.esperar()

    assert almacen.descargas == [
        ("l1", "https://x.cl/a.jpg"),
        ("l1", "https://x.cl/b.jpg"),
    ]


def test_vaciar_la_url_quita_la_imagen_y_no_descarga():
    almacen = AlmacenFalso()
    cargador = CargadorPortadas(almacen)
    cargador.pedir(libro("https://x.cl/a.jpg"))
    cargador.esperar()

    cargador.portada_cambio("https://x.cl/a.jpg", libro(""))
    cargador.esperar()

    assert almacen.obtener("l1") is None
    assert len(almacen.descargas) == 1


def test_una_url_sin_cambios_no_hace_nada():
    almacen = AlmacenFalso()
    cargador = CargadorPortadas(almacen)
    cargador.portada_cambio("https://x.cl/a.jpg", libro("https://x.cl/a.jpg"))
    cargador.esperar()
    assert almacen.descargas == []
