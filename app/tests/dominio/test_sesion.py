from datetime import UTC, datetime, timedelta

import pytest
from dominio.models_sesion import EstadoSesion, SesionLectura


def test_iniciar_sesion():
    """Verifica que una sesión inicia correctamente en estado LEYENDO."""
    sesion = SesionLectura(libro_id="lib-123", usuario_id="usr-1", pagina_inicio=10)
    assert sesion.estado == EstadoSesion.INACTIVA
    assert sesion.inicio_utc is None

    sesion.iniciar()

    assert sesion.estado == EstadoSesion.LEYENDO
    assert sesion.inicio_utc is not None


def test_calcular_paginas_leidas():
    """Verifica el cálculo correcto de páginas leídas en una sesión."""
    sesion = SesionLectura(libro_id="lib-123", usuario_id="usr-1", pagina_inicio=10)
    sesion.iniciar()

    # Simulamos que terminó en la página 25
    sesion.pagina_fin = 25
    sesion.fin_utc = datetime.now(UTC)

    assert sesion.calcular_paginas_leidas() == 15


def test_sesion_con_pausa():
    """Verifica que el tiempo de pausa se descuenta de los minutos netos."""
    sesion = SesionLectura(libro_id="lib-123", usuario_id="usr-1", pagina_inicio=1)

    # Forzamos tiempos controlados para la prueba mockeando las marcas
    sesion.inicio_utc = datetime.now(UTC) - timedelta(minutes=30)
    sesion.fin_utc = datetime.now(UTC)
    sesion.estado = EstadoSesion.LEYENDO

    # Simulamos que estuvo en pausa 10 minutos
    sesion.minutos_pausa = 10.0
    sesion.pagina_fin = 20

    # Duración total: 30 min - 10 min de pausa = 20 min netos
    minutos_netos = sesion.calcular_minutos_netos()
    assert minutos_netos == 20.0


def test_velocidad_ppm():
    """Verifica el cálculo de páginas por minuto (PPM)."""
    sesion = SesionLectura(libro_id="lib-123", usuario_id="usr-1", pagina_inicio=1)
    sesion.inicio_utc = datetime.now(UTC) - timedelta(minutes=10)
    sesion.fin_utc = datetime.now(UTC)
    sesion.pagina_fin = 20  # 19 páginas leídas en 10 minutos netos

    velocidad = sesion.calcular_velocidad_ppm()
    # 19 / 10 = 1.9 PPM
    assert velocidad == 1.9


def nueva_sesion(pagina_inicio: int = 10) -> SesionLectura:
    return SesionLectura(
        libro_id="lib-1", usuario_id="usr-1", pagina_inicio=pagina_inicio
    )


def test_detener_rechaza_pagina_final_menor_a_la_inicial():
    sesion = nueva_sesion(pagina_inicio=10)
    sesion.iniciar()
    with pytest.raises(ValueError):
        sesion.detener(5)


def test_transiciones_iniciar_pausar_reanudar_detener():
    sesion = nueva_sesion()
    assert sesion.estado == EstadoSesion.INACTIVA

    sesion.iniciar()
    assert sesion.estado == EstadoSesion.LEYENDO

    sesion.pausar()
    assert sesion.estado == EstadoSesion.PAUSADA

    sesion.reanudar()
    assert sesion.estado == EstadoSesion.LEYENDO

    sesion.detener(20)
    assert sesion.estado == EstadoSesion.FINALIZADA
    assert sesion.pagina_fin == 20
    assert sesion.fin_utc is not None


def test_detener_en_pausa_cierra_la_pausa():
    sesion = nueva_sesion()
    sesion.iniciar()
    sesion.pausar()
    # Simulamos que la pausa empezó hace 5 minutos
    sesion._inicio_pausa_temp = datetime.now(UTC) - timedelta(minutes=5)

    sesion.detener(20)

    assert sesion.estado == EstadoSesion.FINALIZADA
    assert sesion._inicio_pausa_temp is None
    assert sesion.minutos_pausa == pytest.approx(5.0, abs=0.1)
