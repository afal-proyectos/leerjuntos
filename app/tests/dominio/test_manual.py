import pytest

from dominio.models_libro import Libro
from dominio.servicio_sesion_manual import ServicioSesionManual
from persistencia.memoria.sesiones import RepositorioSesionesMemoria


def test_sesion_manual_valores_invalidos():
    """Verifica que el servicio rechaza páginas y minutos inválidos."""
    repo = RepositorioSesionesMemoria()
    servicio = ServicioSesionManual(repo_sesiones=repo)
    libro = Libro(
        usuario_id="u1",
        titulo="Test",
        autor="Autor",
        genero="Novela",
        total_paginas=200,
    )

    # Página inicial menor a 0
    exito, msg, sesion = servicio.agregar_sesion(
        libro, "u1", pagina_inicio=-1, pagina_fin=50, minutos=30
    )
    assert not exito
    assert sesion is None

    # Página final menor o igual a la inicial
    exito, msg, sesion = servicio.agregar_sesion(
        libro, "u1", pagina_inicio=50, pagina_fin=40, minutos=30
    )
    assert not exito

    # Minutos menores o iguales a cero
    exito, msg, sesion = servicio.agregar_sesion(
        libro, "u1", pagina_inicio=10, pagina_fin=50, minutos=0
    )
    assert not exito


def test_sesion_manual_valida_guarda_en_repo():
    """Verifica que una sesión manual válida se procesa y guarda correctamente en el repositorio."""
    repo = RepositorioSesionesMemoria()
    servicio = ServicioSesionManual(repo_sesiones=repo)
    libro = Libro(
        usuario_id="u1",
        titulo="Test",
        autor="Autor",
        genero="Novela",
        total_paginas=200,
    )

    exito, msg, sesion = servicio.agregar_sesion(
        libro, "u1", pagina_inicio=10, pagina_fin=60, minutos=45
    )

    assert exito is True
    assert sesion is not None
    assert sesion.calcular_paginas_leidas() == 50

    # Comprobar que quedó registrada en memoria
    sesiones_guardadas = repo.obtener_sesiones(libro.id_libro)
    assert len(sesiones_guardadas) == 1
    assert sesiones_guardadas[0].id_sesion == sesion.id_sesion


@pytest.mark.parametrize(
    "inicio, fin",
    [
        (10, 201),  # página final mayor al total (200)
        (250, 260),  # ambas por encima del total
    ],
)
def test_sesion_manual_paginas_sobre_el_total_del_libro(inicio, fin):
    """Verifica que no se acepta una sesión que supere el total de páginas."""
    repo = RepositorioSesionesMemoria()
    servicio = ServicioSesionManual(repo_sesiones=repo)
    libro = Libro(
        usuario_id="u1",
        titulo="Test",
        autor="Autor",
        genero="Novela",
        total_paginas=200,
    )

    exito, msg, sesion = servicio.agregar_sesion(
        libro, "u1", pagina_inicio=inicio, pagina_fin=fin, minutos=30
    )

    assert not exito
    assert sesion is None
    assert repo.obtener_sesiones(libro.id_libro) == []  # no se guardó nada
