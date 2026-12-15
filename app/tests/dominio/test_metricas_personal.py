from datetime import UTC, datetime, timedelta
import pytest

from dominio.models_libro import Libro
from dominio.models_sesion import EstadoSesion, SesionLectura
from dominio.servicio_metricas_genero import ServicioMetricasGenero
from dominio.servicio_metricaspersonal import ServicioMetricasPersonal


def test_acumulado_anual_vacio():
    """Verifica el acumulado anual cuando no hay sesiones en el año actual."""
    anio_actual = datetime.now(UTC).year
    res = ServicioMetricasPersonal.calcular_acumulado_anual([], [], anio=anio_actual)
    assert res["anio"] == anio_actual
    assert res["horas_leidas_anual"] == 0.0
    assert res["libros_terminados_anual"] == 0
    assert res["total_sesiones_anual"] == 0


def test_acumulado_anual_con_datos():
    """Verifica el cálculo de horas, sesiones y libros terminados en el año."""
    anio_actual = datetime.now(UTC).year
    libro = Libro(
        usuario_id="u1",
        titulo="Dune",
        autor="Frank Herbert",
        genero="Ciencia Ficción",
        total_paginas=100,
    )

    sesion = SesionLectura(libro_id=libro.id_libro, usuario_id="u1", pagina_inicio=0)
    sesion.inicio_utc = datetime(anio_actual, 5, 10, 12, 0, tzinfo=UTC)
    sesion.fin_utc = sesion.inicio_utc + timedelta(minutes=120)
    sesion.pagina_fin = 100
    sesion.estado = EstadoSesion.GUARDADA

    res = ServicioMetricasPersonal.calcular_acumulado_anual(
        [sesion], [libro], anio=anio_actual
    )
    assert res["horas_leidas_anual"] == 2.0
    assert res["libros_terminados_anual"] == 1
    assert res["total_sesiones_anual"] == 1


def test_metricas_por_genero_y_sin_genero():
    """Verifica la agrupación por género y el manejo de libros sin género explícito."""
    anio_actual = datetime.now(UTC).year
    libro_con_gen = Libro(
        usuario_id="u1",
        titulo="Fundación",
        autor="Asimov",
        genero=" Ciencia Ficción ",
        total_paginas=200,
    )
    libro_sin_gen = Libro(
        usuario_id="u1", titulo="Apuntes", autor="N.N.", genero="", total_paginas=50
    )

    s1 = SesionLectura(
        libro_id=libro_con_gen.id_libro, usuario_id="u1", pagina_inicio=0
    )
    s1.inicio_utc = datetime(anio_actual, 3, 1, 10, 0, tzinfo=UTC)
    s1.fin_utc = s1.inicio_utc + timedelta(minutes=60)
    s1.pagina_fin = 50
    s1.estado = EstadoSesion.GUARDADA

    s2 = SesionLectura(
        libro_id=libro_sin_gen.id_libro, usuario_id="u1", pagina_inicio=0
    )
    s2.inicio_utc = datetime(anio_actual, 3, 2, 10, 0, tzinfo=UTC)
    s2.fin_utc = s2.inicio_utc + timedelta(minutes=30)
    s2.pagina_fin = 20
    s2.estado = EstadoSesion.GUARDADA

    resultado = ServicioMetricasGenero.calcular_por_genero(
        [s1, s2], [libro_con_gen, libro_sin_gen], anio=anio_actual
    )

    assert len(resultado) == 2
    # El orden es por minutos totales descendente (60 min vs 30 min)
    assert resultado[0]["genero"] == "Ciencia Ficción"
    assert resultado[0]["total_paginas"] == 50
    assert resultado[1]["genero"] == "Sin género"
    assert resultado[1]["total_paginas"] == 20


def test_acumulado_anual_con_sesion_de_pagina_final_cero():
    """Una sesión que termina en la página 0 no debe romper las estadísticas."""
    anio_actual = datetime.now(UTC).year
    libro = Libro(
        usuario_id="u1",
        titulo="Dune",
        autor="Frank Herbert",
        genero="Ciencia Ficción",
        total_paginas=100,
    )

    sesion = SesionLectura(libro_id=libro.id_libro, usuario_id="u1", pagina_inicio=0)
    sesion.inicio_utc = datetime(anio_actual, 5, 10, 12, 0, tzinfo=UTC)
    sesion.fin_utc = sesion.inicio_utc + timedelta(minutes=10)
    sesion.pagina_fin = 0
    sesion.estado = EstadoSesion.GUARDADA

    res = ServicioMetricasPersonal.calcular_acumulado_anual(
        [sesion], [libro], anio=anio_actual
    )
    assert res["total_sesiones_anual"] == 1
    assert res["libros_terminados_anual"] == 0
