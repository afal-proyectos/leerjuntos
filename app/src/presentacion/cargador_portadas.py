"""Descarga portadas en segundo plano, de una en una (sin Flet: se prueba sin interfaz)."""

import queue
import threading
from collections.abc import Callable

from dominio.puertos.almacen_portadas import AlmacenPortadas

AlTerminar = Callable[[str | None], None]


class CargadorPortadas:
    def __init__(self, almacen: AlmacenPortadas):
        self._almacen = almacen
        self._cola: queue.Queue = queue.Queue()
        self._candado = threading.Lock()
        self._avisos: dict[tuple[str, str], list[AlTerminar]] = {}  # en descarga
        self._fallidas: set[tuple[str, str]] = (
            set()
        )  # no se reintentan en esta ejecución
        self._vigente: dict[str, str] = {}  # id_libro -> URL que importa hoy
        self._hilo: threading.Thread | None = None

    def ruta(self, libro) -> str | None:
        """Ruta de la portada ya guardada; None si el libro no tiene o aún no se descargó."""
        if not libro.portada_url:
            return None
        return self._almacen.obtener(libro.id_libro)

    def pedir(self, libro, al_terminar: AlTerminar | None = None) -> None:
        """Pide descargar la portada. `al_terminar` recibe la ruta, o None si falló."""
        if not libro.portada_url:
            return
        clave = (libro.id_libro, libro.portada_url)
        with self._candado:
            if clave in self._fallidas:
                return
            self._vigente[libro.id_libro] = libro.portada_url
            if clave in self._avisos:  # ya está en cola: solo se suma el aviso
                if al_terminar:
                    self._avisos[clave].append(al_terminar)
                return
            self._avisos[clave] = [al_terminar] if al_terminar else []
            if self._hilo is None:
                self._hilo = threading.Thread(target=self._trabajar, daemon=True)
                self._hilo.start()
        self._cola.put(clave)

    def portada_cambio(self, url_anterior: str, libro) -> None:
        """Llamar tras guardar un libro editado: si la URL cambió, quita la imagen
        vieja y pide la nueva (si la URL quedó vacía, solo quita)."""
        if libro.portada_url == url_anterior:
            return
        with self._candado:
            self._vigente.pop(libro.id_libro, None)
        self._almacen.quitar(libro.id_libro)
        self.pedir(libro)

    def esperar(self) -> None:
        """Bloquea hasta vaciar la cola (pensado para pruebas)."""
        self._cola.join()

    def _trabajar(self) -> None:
        while True:
            clave = self._cola.get()
            id_libro, url = clave
            ruta = None
            if self._vigente.get(id_libro) == url:
                try:
                    ruta = self._almacen.guardar(id_libro, url)
                except Exception:  # noqa: BLE001 - el hilo no debe morir
                    ruta = None
                if self._vigente.get(id_libro) != url:  # cambió mientras se descargaba
                    self._almacen.quitar(id_libro)
                    ruta = None
            with self._candado:
                avisos = self._avisos.pop(clave, [])
                if ruta is None and self._vigente.get(id_libro) == url:
                    self._fallidas.add(clave)
            for aviso in avisos:
                try:
                    aviso(ruta)
                except Exception:  # noqa: BLE001 - la vista pudo cerrarse
                    pass
            self._cola.task_done()
