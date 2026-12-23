"""Adaptador del puerto CatalogoLibros para Open Library (solo librería estándar)."""

import http.client
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable

from dominio.models_datos_libro import DatosLibro
from dominio.puertos.catalogo_libros import CatalogoLibros, CatalogoNoDisponible

NOMBRE_APP = "LeerJuntos/1.0"
URL_BASE = "https://openlibrary.org/search.json"
URL_PORTADA = "https://covers.openlibrary.org/b/id/{cover_id}-M.jpg"
CAMPOS = "key,title,author_name,number_of_pages_median,cover_i"
MAX_RESULTADOS = 10
TIEMPO_ESPERA = 8  # segundos
INTERVALO_MINIMO = 1.0  # segundos entre solicitudes (límite sin identificarse)
MAX_BYTES = 1_000_000
MENSAJE_ERROR = "No se pudo consultar el catálogo; puedes ingresar el libro a mano."

# (url, cabeceras, tiempo_espera) -> (código HTTP, cuerpo)
Solicitud = Callable[[str, dict[str, str], float], tuple[int, bytes]]


def agente_usuario(contacto: str) -> str:
    return f"{NOMBRE_APP} ({contacto})"


def url_busqueda(texto: str) -> str:
    parametros = {
        "q": " ".join(texto.split()),
        "fields": CAMPOS,
        "limit": MAX_RESULTADOS,
    }
    return f"{URL_BASE}?{urllib.parse.urlencode(parametros)}"


def solicitar_http(
    url: str, cabeceras: dict[str, str], tiempo_espera: float
) -> tuple[int, bytes]:
    """Solicitud real. Los errores de red salen como OSError; los HTTP, como código."""
    peticion = urllib.request.Request(url, headers=cabeceras)
    try:
        with urllib.request.urlopen(peticion, timeout=tiempo_espera) as respuesta:
            return respuesta.status, respuesta.read(MAX_BYTES)
    except urllib.error.HTTPError as error:
        return error.code, b""


def _texto(valor) -> str:
    return valor.strip() if isinstance(valor, str) else ""


def _primer_texto(valor) -> str:
    if isinstance(valor, list):
        for elemento in valor:
            texto = _texto(elemento)
            if texto:
                return texto
    return ""


def _entero_positivo(valor) -> int | None:
    if isinstance(valor, int) and not isinstance(valor, bool) and valor > 0:
        return valor
    return None


def _a_datos_libro(doc) -> DatosLibro | None:
    """Única función que convierte un resultado de Open Library en DatosLibro.
    Sin título no hay resultado útil; el resto de los campos puede faltar."""
    if not isinstance(doc, dict):
        return None
    titulo = _texto(doc.get("title"))
    if not titulo:
        return None
    portada = _entero_positivo(doc.get("cover_i"))
    return DatosLibro(
        titulo=titulo,
        autor=_primer_texto(doc.get("author_name")),
        id_externo=_texto(doc.get("key")),
        # Sin género a propósito: `subject` de Open Library mezcla series, personajes
        # y lugares (spike HU-1.5); el género lo escribe el lector.
        total_paginas=_entero_positivo(doc.get("number_of_pages_median")),
        portada_url=URL_PORTADA.format(cover_id=portada) if portada else None,
    )


class CatalogoOpenLibrary(CatalogoLibros):
    """Adaptador de Open Library. A internet solo sale el texto de la búsqueda."""

    def __init__(
        self,
        contacto: str,
        solicitud: Solicitud = solicitar_http,
        reloj: Callable[[], float] = time.monotonic,
        pausa: Callable[[float], None] = time.sleep,
    ):
        self._cabeceras = {
            "User-Agent": agente_usuario(contacto),
            "Accept": "application/json",
        }
        self._solicitud = solicitud  # inyectable: las pruebas no usan internet
        self._reloj = reloj
        self._pausa = pausa
        self._ultima: float | None = None

    def _respetar_intervalo(self) -> None:
        if self._ultima is not None:
            espera = self._ultima + INTERVALO_MINIMO - self._reloj()
            if espera > 0:
                self._pausa(espera)
        self._ultima = self._reloj()

    def buscar(self, texto: str) -> list[DatosLibro]:
        consulta = " ".join(texto.split())
        if not consulta:
            return []

        self._respetar_intervalo()
        try:
            estado, cuerpo = self._solicitud(
                url_busqueda(consulta), self._cabeceras, TIEMPO_ESPERA
            )
        except (OSError, http.client.HTTPException) as ex:
            raise CatalogoNoDisponible(MENSAJE_ERROR) from ex
        if estado != 200:
            raise CatalogoNoDisponible(MENSAJE_ERROR)

        try:
            docs = json.loads(cuerpo)["docs"]
        except (ValueError, KeyError, TypeError) as ex:
            raise CatalogoNoDisponible(MENSAJE_ERROR) from ex
        if not isinstance(docs, list):
            raise CatalogoNoDisponible(MENSAJE_ERROR)

        resultados = [_a_datos_libro(doc) for doc in docs]
        return [r for r in resultados if r is not None][:MAX_RESULTADOS]
