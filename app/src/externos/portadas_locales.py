"""Adaptador del puerto AlmacenPortadas: guarda las portadas en una carpeta local."""

import os
import re
import urllib.error
import urllib.request
from collections.abc import Callable
from http.client import HTTPException
from pathlib import Path
from urllib.parse import urlsplit

from dominio.models_libro import es_url_portada_valida
from dominio.puertos.almacen_portadas import AlmacenPortadas

NOMBRE_APP = "LeerJuntos/1.0"
TIEMPO_ESPERA = 8  # segundos
MAX_BYTES = 2_000_000
EXTENSIONES = ("jpg", "png", "webp")
_ID_SEGURO = re.compile(r"^[A-Za-z0-9_-]{1,64}$")

# (url, cabeceras, tiempo_espera, max_bytes) -> (código HTTP, cuerpo)
Descarga = Callable[[str, dict[str, str], float, int], tuple[int, bytes]]


class _SoloHttps(urllib.request.HTTPRedirectHandler):
    """No sigue redirecciones que bajen a http."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.lower().startswith("https://"):
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_ABRIDOR = urllib.request.build_opener(_SoloHttps)


def descargar_http(
    url: str, cabeceras: dict[str, str], tiempo_espera: float, max_bytes: int
) -> tuple[int, bytes]:
    """Descarga real. Los errores de red salen como OSError; los HTTP, como código."""
    peticion = urllib.request.Request(url, headers=cabeceras)
    try:
        with _ABRIDOR.open(peticion, timeout=tiempo_espera) as respuesta:
            return respuesta.status, respuesta.read(max_bytes + 1)
    except urllib.error.HTTPError as error:
        return error.code, b""


def _extension(contenido: bytes) -> str | None:
    """Extensión según el contenido real (nunca según la URL); None si no es imagen."""
    if contenido.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if contenido.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if contenido[:4] == b"RIFF" and contenido[8:12] == b"WEBP":
        return "webp"
    return None


def _es_https(url: str) -> bool:
    url = url.strip()
    return bool(url) and es_url_portada_valida(url) and bool(urlsplit(url).hostname)


class AlmacenPortadasLocal(AlmacenPortadas):
    """Guarda `<id_libro>.<jpg|png|webp>` en una carpeta. A internet solo sale la
    solicitud de la imagen a la URL elegida."""

    def __init__(self, carpeta: str, descarga: Descarga = descargar_http):
        self._carpeta = Path(carpeta)
        self._descarga = descarga  # inyectable: las pruebas no usan internet

    def _rutas(self, id_libro: str) -> list[Path]:
        return [self._carpeta / f"{id_libro}.{ext}" for ext in EXTENSIONES]

    def obtener(self, id_libro: str) -> str | None:
        if not _ID_SEGURO.match(id_libro):
            return None
        for ruta in self._rutas(id_libro):
            if ruta.is_file():
                return str(ruta)
        return None

    def guardar(self, id_libro: str, url: str) -> str | None:
        if not _ID_SEGURO.match(id_libro) or not _es_https(url):
            return None
        cabeceras = {"User-Agent": NOMBRE_APP, "Accept": "image/*"}
        try:
            estado, contenido = self._descarga(
                url.strip(), cabeceras, TIEMPO_ESPERA, MAX_BYTES
            )
        except (OSError, HTTPException):
            return None
        extension = _extension(contenido)
        if estado != 200 or len(contenido) > MAX_BYTES or extension is None:
            return None
        try:
            self._carpeta.mkdir(parents=True, exist_ok=True)
            destino = self._carpeta / f"{id_libro}.{extension}"
            temporal = destino.with_name(destino.name + ".tmp")
            temporal.write_bytes(contenido)
            os.replace(temporal, destino)  # reemplazo atómico
            for otra in self._rutas(id_libro):
                if otra != destino:
                    otra.unlink(missing_ok=True)
        except OSError:
            return None
        return str(destino)

    def quitar(self, id_libro: str) -> None:
        if not _ID_SEGURO.match(id_libro):
            return
        for ruta in self._rutas(id_libro):
            try:
                ruta.unlink(missing_ok=True)
            except OSError:
                pass
