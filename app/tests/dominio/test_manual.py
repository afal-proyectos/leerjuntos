import pytest
from dominio.models_libro import Libro
from dominio.servicio_sesion_manual import ServicioSesionManual
from persistencia.memoria.libros import RepositorioLibrosMemoria
from persistencia.memoria.sesiones import RepositorioSesionesMemoria


def crear_servicio(total_paginas: int = 200):
    """Devuelve (servicio, repo_sesiones, repo_libros, libro) con el libro ya guardado."""
    libro = Libro(
        usuario_id="u1",
        titulo="Test",
        autor="Autor",
        genero="Novela",
        total_paginas=total_paginas,
    )
    repo_libros = RepositorioLibrosMemoria([libro])
    repo_sesiones = RepositorioSesionesMemoria()
    servicio = ServicioSesionManual(
        repo_sesiones=repo_sesiones, repo_libros=repo_libros
    )
    return servicio, repo_sesiones, repo_libros, libro


def test_sesion_manual_valores_invalidos():
    """Verifica que el servicio rechaza páginas y minutos inválidos."""
    servicio, _, _, libro = crear_servicio()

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
    """Verifica que una sesión manual válida se procesa y guarda correctamente."""
    servicio, repo_sesiones, _, libro = crear_servicio()

    exito, msg, sesion = servicio.agregar_sesion(
        libro, "u1", pagina_inicio=10, pagina_fin=60, minutos=45
    )

    assert exito is True
    assert sesion is not None
    assert sesion.calcular_paginas_leidas() == 50

    sesiones_guardadas = repo_sesiones.obtener_sesiones(libro.id_libro)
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
    servicio, repo_sesiones, _, libro = crear_servicio()

    exito, msg, sesion = servicio.agregar_sesion(
        libro, "u1", pagina_inicio=inicio, pagina_fin=fin, minutos=30
    )

    assert not exito
    assert sesion is None
    assert repo_sesiones.obtener_sesiones(libro.id_libro) == []  # no se guardó nada


def test_sesion_manual_rechaza_un_libro_borrado():
    """Verifica que no se guardan sesiones en un libro que ya no está en la biblioteca."""
    servicio, repo_sesiones, repo_libros, libro = crear_servicio()
    repo_libros.borrar_libro(libro.id_libro)

    exito, msg, sesion = servicio.agregar_sesion(
        libro, "u1", pagina_inicio=10, pagina_fin=60, minutos=45
    )

    assert not exito
    assert sesion is None
    assert "biblioteca" in msg
    assert repo_sesiones.obtener_sesiones(libro.id_libro) == []


def test_sesion_manual_usa_el_total_vigente_del_libro():
    """Si el libro se editó, la validación usa el total guardado, no el de la copia vieja."""
    servicio, _, repo_libros, libro = crear_servicio(total_paginas=200)
    editado = repo_libros.obtener_libro_por_id(libro.id_libro)
    editado.total_paginas = 100
    repo_libros.editar_libro(editado)

    exito, _, _ = servicio.agregar_sesion(
        libro,
        "u1",
        pagina_inicio=10,
        pagina_fin=150,
        minutos=30,  # la copia vieja dice 200
    )
    assert not exito
