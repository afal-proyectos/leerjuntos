from datetime import UTC, datetime, timedelta
from typing import Any

from dominio.models_libro import Libro
from dominio.models_sesion import EstadoSesion, SesionLectura


class CalculadorProyecciones:
    """
    Servicio encargado de generar pares ordenados (tiempo, páginas)
    y realizar proyecciones de finalización de lectura mediante regresión lineal/promedio.
    """

    @staticmethod
    def obtener_pares_ordenados(
        sesiones: list[SesionLectura],
    ) -> list[tuple[float, int]]:
        """
        Genera una lista de pares ordenados (x, y) donde:
        - x = tiempo acumulado neto en minutos
        - y = página final alcanzada en cada sesión
        """
        # Filtrar solo sesiones finalizadas o guardadas
        sesiones_completas = [
            s
            for s in sesiones
            if s.estado in (EstadoSesion.FINALIZADA, EstadoSesion.GUARDADA)
            and s.pagina_fin is not None
        ]

        # Ordenar por tiempo de inicio UTC
        sesiones_completas.sort(
            key=lambda s: s.inicio_utc if s.inicio_utc else datetime.min
        )

        pares: list[tuple[float, int]] = []
        tiempo_acumulado = 0.0

        for s in sesiones_completas:
            tiempo_acumulado += s.calcular_minutos_netos()
            if s.pagina_fin is not None:
                pares.append((round(tiempo_acumulado, 2), s.pagina_fin))

        return pares

    @classmethod
    def estimar_tiempo_restante(
        cls,
        libro: Libro,
        sesiones: list[SesionLectura],
        pagina_actual: int,
    ) -> dict[str, Any]:
        """
        Calcula los minutos restantes y la fecha estimada de finalización del libro
        basándose en la velocidad promedio obtenida de las sesiones históricas.
        """
        paginas_restantes = libro.total_paginas - pagina_actual
        if paginas_restantes <= 0:
            return {
                "paginas_restantes": 0,
                "minutos_estimados_restantes": 0.0,
                "horas_estimadas_restantes": 0.0,
                "fecha_estimada_fin": datetime.now(UTC).strftime("%Y-%m-%d"),
                "completado": True,
            }

        pares = cls.obtener_pares_ordenados(sesiones)
        if not pares:
            return {
                "paginas_restantes": paginas_restantes,
                "minutos_estimados_restantes": None,
                "horas_estimadas_restantes": None,
                "fecha_estimada_fin": None,
                "completado": False,
            }

        # Cálculo de la tasa promedio (PPM global para este libro)
        total_minutos = pares[-1][0]
        paginas_avanzadas = (
            pagina_actual - sesiones[0].pagina_inicio if sesiones else pagina_actual
        )

        if total_minutos <= 0 or paginas_avanzadas <= 0:
            ppm_promedio = 0.5  # Valor por defecto prudente (0.5 pag/min)
        else:
            ppm_promedio = paginas_avanzadas / total_minutos

        minutos_restantes = round(paginas_restantes / ppm_promedio, 2)
        horas_restantes = round(minutos_restantes / 60.0, 2)

        # Estimación de fecha proyectando 30 minutos de lectura diaria promedio
        dias_estimados = max(1, int(minutos_restantes / 30.0))
        fecha_fin = datetime.now(UTC) + timedelta(days=dias_estimados)

        return {
            "paginas_restantes": paginas_restantes,
            "minutos_estimados_restantes": minutos_restantes,
            "horas_estimadas_restantes": horas_restantes,
            "fecha_estimada_fin": fecha_fin.strftime("%Y-%m-%d"),
            "ppm_utilizado": round(ppm_promedio, 2),
            "completado": False,
        }
