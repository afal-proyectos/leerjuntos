import ast
from pathlib import Path

DOMINIO = Path(__file__).resolve().parents[2] / "src" / "dominio"
PROHIBIDOS = {
    "urllib",
    "http",
    "externos",
    "persistencia",
    "presentacion",
    "flet",
    "supabase",
    "sqlite3",
}


def test_el_dominio_no_importa_red_infraestructura_ni_interfaz():
    encontrados = []
    for archivo in DOMINIO.rglob("*.py"):
        arbol = ast.parse(archivo.read_text(encoding="utf-8"))
        for nodo in ast.walk(arbol):
            if isinstance(nodo, ast.Import):
                modulos = [a.name for a in nodo.names]
            elif isinstance(nodo, ast.ImportFrom) and nodo.level == 0:
                modulos = [nodo.module or ""]
            else:
                continue
            for modulo in modulos:
                if modulo.split(".")[0] in PROHIBIDOS:
                    encontrados.append(f"{archivo.name}: {modulo}")
    assert encontrados == []
