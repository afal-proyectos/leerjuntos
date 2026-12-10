from dominio.controlador_lectura import ControladorLectura
from persistencia.memoria.libros import RepositorioLibrosMemoria
from persistencia.memoria.sesiones import RepositorioSesionesMemoria


def crear_controlador():
    return ControladorLectura(RepositorioLibrosMemoria(), RepositorioSesionesMemoria())


def test_editar_libro_actualiza_los_datos():
    ctrl = crear_controlador()
    libro = ctrl.registrar_libro("u1", "Quijote", "Cervantes", "Novela", 200)

    libro.titulo = "Don Quijote"
    assert ctrl.editar_libro(libro) is True
    assert ctrl.obtener_biblioteca("u1")[0].titulo == "Don Quijote"


def test_borrar_libro_lo_quita_de_la_biblioteca():
    ctrl = crear_controlador()
    libro = ctrl.registrar_libro("u1", "Quijote", "Cervantes", "Novela", 200)

    assert ctrl.borrar_libro(libro.id_libro) is True
    assert ctrl.obtener_biblioteca("u1") == []
    assert ctrl.borrar_libro(libro.id_libro) is False
