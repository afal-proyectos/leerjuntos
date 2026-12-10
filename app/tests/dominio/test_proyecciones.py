from datetime import UTC, datetime, timedelta
import pytest

from dominio.calcular_proyecciones import CalculadorProyecciones
from dominio.models_libro import Libro
from dominio.models_sesion import EstadoSesion, SesionLectura


def test_proyecciones_sin_sesiones():
    """Verifica el comportamiento cuando un libro no tiene sesiones registradas."""
    libro = Libro(usuario_id="usr-1", titulo="Cien años de soledad", autor="Gabriel García Márquez", genero="Novela", total_paginas=400)
    resultado = CalculadorProyecciones.estimar_tiempo_restante(libro, [], pagina_actual=0)

    assert resultado["paginas_restantes"] == 400
    assert resultado["minutos_estimados_restantes"] is None
    assert resultado["horas_estimadas_restantes"] is None
    assert resultado["fecha_estimada_fin"] is None
    assert resultado["completado"] is False


def test_proyecciones_con_sesiones():
    """Verifica el cálculo de proyecciones con un historial de sesiones válido."""
    libro = Libro(usuario_id="usr-1", titulo="El Hobbit", autor="J.R.R. Tolkien", genero="Fantasía", total_paginas=300)
    
    sesion = SesionLectura(libro_id=libro.id_libro, usuario_id="usr-1", pagina_inicio=0)
    sesion.inicio_utc = datetime.now(UTC) - timedelta(minutes=60)
    sesion.fin_utc = datetime.now(UTC)
    sesion.pagina_fin = 60
    sesion.minutos_pausa = 0.0
    sesion.estado = EstadoSesion.GUARDADA

    resultado = CalculadorProyecciones.estimar_tiempo_restante(libro, [sesion], pagina_actual=60)

    assert resultado["paginas_restantes"] == 240
    assert resultado["minutos_estimados_restantes"] is not None
    assert resultado["minutos_estimados_restantes"] > 0
    assert resultado["completado"] is False


def test_proyecciones_libro_completado():
    """Verifica que el sistema detecta correctamente cuando el libro ya se completó."""
    libro = Libro(usuario_id="usr-1", titulo="1984", autor="George Orwell", genero="Ciencia Ficción", total_paginas=200)
    resultado = CalculadorProyecciones.estimar_tiempo_restante(libro, [], pagina_actual=200)

    assert resultado["paginas_restantes"] == 0
    assert resultado["minutos_estimados_restantes"] == 0.0
    assert resultado["horas_estimadas_restantes"] == 0.0
    assert resultado["completado"] is True


def test_proyecciones_velocidad_cero():
    """Verifica manejo seguro cuando las sesiones registradas tienen 0 minutos netos o avance cero."""
    libro = Libro(usuario_id="usr-1", titulo="Poemas", autor="Desconocido", genero="Poesía", total_paginas=100)
    
    sesion = SesionLectura(libro_id=libro.id_libro, usuario_id="usr-1", pagina_inicio=10)
    sesion.inicio_utc = datetime.now(UTC)
    sesion.fin_utc = datetime.now(UTC) # 0 minutos netos
    sesion.pagina_fin = 10
    sesion.estado = EstadoSesion.GUARDADA

    resultado = CalculadorProyecciones.estimar_tiempo_restante(libro, [sesion], pagina_actual=10)

    assert resultado["paginas_restantes"] == 90
    assert resultado["minutos_estimados_restantes"] is not None
    assert resultado["completado"] is False
