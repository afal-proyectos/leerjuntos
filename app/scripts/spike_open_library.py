"""Spike de HU-1.5: guarda respuestas reales de Open Library y resume sus campos.

Uso (desde app/, con el entorno virtual activo):
    python scripts/spike_open_library.py
    python scripts/spike_open_library.py "búsqueda 1" "búsqueda 2" "búsqueda 3"

Hace 3 búsquedas + 1 prueba de portada, con 1 segundo entre solicitudes.
"""

import json
import re
import sys
import time
import unicodedata
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from externos.open_library import (  # noqa: E402
    CAMPOS,
    URL_PORTADA,
    agente_usuario,
    solicitar_http,
    url_busqueda,
)

CONTACTO = "leerjuntos.app@gmail.com"
CARPETA = RAIZ / "tests" / "fixtures"
# popular, en español y uno poco conocido (cámbialo si las tres traen portada)
BUSQUEDAS = [
    "the hobbit tolkien",
    "cien años de soledad garcía márquez",
    "tratado de lectura veloz",
]


def nombre_archivo(consulta: str) -> str:
    base = unicodedata.normalize("NFKD", consulta).encode("ascii", "ignore").decode()
    return (
        "open_library_"
        + re.sub(r"[^a-z0-9]+", "_", base.lower()).strip("_")[:40]
        + ".json"
    )


def resumir(consulta: str, docs: list) -> None:
    print(f"\n== {consulta!r}: {len(docs)} resultados")
    for campo in CAMPOS.split(","):
        presentes = sum(1 for d in docs if d.get(campo))
        print(f"   {campo:<24} {presentes}/{len(docs)}")


def probar_portada(cover_id: int, cabeceras: dict) -> None:
    url = URL_PORTADA.format(cover_id=cover_id)
    try:
        peticion = urllib.request.Request(url, headers=cabeceras)
        with urllib.request.urlopen(peticion, timeout=8) as r:
            print(
                f"\nPortada {url}\n   -> {r.status} {r.headers.get_content_type()} ({r.geturl()})"
            )
    except OSError as ex:
        print(f"\nPortada {url}\n   -> falló: {ex}")


def main(consultas: list[str]) -> None:
    CARPETA.mkdir(parents=True, exist_ok=True)
    cabeceras = {"User-Agent": agente_usuario(CONTACTO), "Accept": "application/json"}
    primera_portada = None

    for i, consulta in enumerate(consultas):
        if i:
            time.sleep(1.1)
        estado, cuerpo = solicitar_http(url_busqueda(consulta), cabeceras, 8)
        if estado != 200:
            print(f"\n== {consulta!r}: HTTP {estado}")
            continue
        datos = json.loads(cuerpo)
        destino = CARPETA / nombre_archivo(consulta)
        destino.write_text(
            json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        docs = datos.get("docs", [])
        resumir(consulta, docs)
        print(f"   guardado en {destino.relative_to(RAIZ)}")
        if primera_portada is None:
            primera_portada = next(
                (d["cover_i"] for d in docs if d.get("cover_i")), None
            )

    if primera_portada:
        time.sleep(1.1)
        probar_portada(primera_portada, cabeceras)


if __name__ == "__main__":
    main(sys.argv[1:] or BUSQUEDAS)
