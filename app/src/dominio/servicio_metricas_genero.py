from datetime import UTC, datetime

from dominio.models_libro import Libro
from dominio.models_sesion import SesionLectura

SIN_GENERO = "Sin género"


class ServicioMetricasGenero:
    """Agrupa las sesiones del año por género literario del libro."""

    @staticmethod
    def _normalizar(genero: str | None) -> str:
        """Quita espacios sobrantes: 'Infantil ' -> 'Infantil'."""
        return " ".join((genero or "").split())

    @staticmethod
    def calcular_por_genero(
        sesiones_usuario: list[SesionLectura],
        libros_usuario: list[Libro],
        anio: int | None = None,
    ) -> list[dict]:
        if anio is None:
            anio = datetime.now(UTC).year

        # libro_id -> clave de género (sin distinguir mayúsculas); '' = sin género
        clave_por_libro: dict[str, str] = {}
        nombre_por_clave: dict[str, str] = {}
        for libro in libros_usuario:
            limpio = ServicioMetricasGenero._normalizar(libro.genero)
            clave = limpio.casefold()
            clave_por_libro[libro.id_libro] = clave
            if clave not in nombre_por_clave:
                nombre_por_clave[clave] = (
                    limpio[:1].upper() + limpio[1:] if limpio else SIN_GENERO
                )

        acumulado: dict[str, dict] = {}
        for s in sesiones_usuario:
            if not s.inicio_utc or s.inicio_utc.year != anio or s.pagina_fin is None:
                continue
            clave = clave_por_libro.get(s.libro_id)
            if clave is None:
                continue
            datos = acumulado.setdefault(
                clave, {"sesiones": 0, "paginas": 0, "minutos": 0.0}
            )
            datos["sesiones"] += 1
            datos["paginas"] += s.calcular_paginas_leidas()
            datos["minutos"] += s.calcular_minutos_netos()

        resultado = []
        for clave, d in acumulado.items():
            resultado.append(
                {
                    "genero": nombre_por_clave[clave],
                    "total_sesiones": d["sesiones"],
                    "total_paginas": d["paginas"],
                    "minutos_totales": d["minutos"],
                    "velocidad_ppm": (
                        round(d["paginas"] / d["minutos"], 2)
                        if d["minutos"] > 0
                        else 0.0
                    ),
                    "promedio_paginas_sesion": round(d["paginas"] / d["sesiones"], 1),
                }
            )

        # Primero los géneros a los que más tiempo se ha dedicado
        resultado.sort(key=lambda r: r["minutos_totales"], reverse=True)
        return resultado
