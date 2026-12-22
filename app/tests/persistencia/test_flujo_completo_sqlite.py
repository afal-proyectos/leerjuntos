"""Flujo de principio a fin sobre SQLite, sin interfaz: lo que hace la app al abrirse y usarse."""

from datetime import UTC, datetime
from types import SimpleNamespace

from dominio.controlador_lectura import ControladorLectura
from dominio.servicio_autenticacion import ServicioAutenticacion
from dominio.servicio_metricaspersonal import ServicioMetricasPersonal
from dominio.servicio_sesion_manual import ServicioSesionManual
from persistencia.sqlite.conexion import aplicar_migraciones
from persistencia.sqlite.libros import RepositorioLibrosSQLite
from persistencia.sqlite.sesiones import RepositorioSesionesSQLite
from persistencia.sqlite.usuarios import RepositorioUsuariosSQLite


def abrir_app(db):
    """Arma los servicios como lo hace main.py: una instancia nueva por cada 'apertura'."""
    aplicar_migraciones(db)
    repo_libros = RepositorioLibrosSQLite(db)
    repo_sesiones = RepositorioSesionesSQLite(db)
    repo_usuarios = RepositorioUsuariosSQLite(db)
    return SimpleNamespace(
        repo_sesiones=repo_sesiones,
        ctrl=ControladorLectura(repo_libros, repo_sesiones),
        auth=ServicioAutenticacion(repo_usuarios),
        manual=ServicioSesionManual(repo_sesiones, repo_libros),
    )


def test_cuenta_libro_y_sesiones_sobreviven_a_cerrar_y_abrir_la_app(tmp_path):
    db = str(tmp_path / "leerjuntos.db")
    app = abrir_app(db)

    exito, _, _ = app.auth.registrar_usuario("ana@correo.com", "Ana", "12345")
    assert exito is True
    exito, _, usuario = app.auth.iniciar_sesion("ana", "12345")
    assert exito is True

    libro = app.ctrl.registrar_libro(
        usuario.id_usuario, "Quijote", "Cervantes", "Novela", 200
    )

    sesion = app.ctrl.iniciar_sesion_lectura(libro.id_libro, usuario.id_usuario, 0)
    app.ctrl.finalizar_y_guardar_sesion(sesion, 30)  # sesión con cronómetro
    exito, _, _ = app.manual.agregar_sesion(
        libro, usuario.id_usuario, 30, 80, 45
    )  # sesión manual
    assert exito is True

    # Se "cierra" la app y se vuelve a abrir sobre el mismo archivo
    app = abrir_app(db)

    exito, _, usuario = app.auth.iniciar_sesion("ANA", "12345")
    assert exito is True
    libros = app.ctrl.obtener_biblioteca(usuario.id_usuario)
    assert [l.titulo for l in libros] == ["Quijote"]

    sesiones = app.repo_sesiones.obtener_sesiones(libros[0].id_libro)
    assert len(sesiones) == 2
    assert max(s.pagina_fin for s in sesiones) == 80

    # Las estadísticas leen los datos guardados en SQLite
    acumulado = ServicioMetricasPersonal.calcular_acumulado_anual(
        app.repo_sesiones.obtener_sesiones_por_usuario(usuario.id_usuario),
        libros,
        datetime.now(UTC).year,
    )
    assert acumulado["total_sesiones_anual"] == 2
    assert acumulado["libros_terminados_anual"] == 0


def test_libro_borrado_no_cuenta_en_estadisticas_ni_reaparece_al_reabrir(tmp_path):
    db = str(tmp_path / "leerjuntos.db")
    app = abrir_app(db)
    app.auth.registrar_usuario("ana@correo.com", "Ana", "12345")
    _, _, usuario = app.auth.iniciar_sesion("ana", "12345")
    libro = app.ctrl.registrar_libro(
        usuario.id_usuario, "Quijote", "Cervantes", "Novela", 200
    )
    exito, _, _ = app.manual.agregar_sesion(libro, usuario.id_usuario, 0, 50, 30)
    assert exito is True

    assert app.ctrl.borrar_libro(libro.id_libro) is True

    # Se "cierra" la app y se vuelve a abrir sobre el mismo archivo
    app = abrir_app(db)
    _, _, usuario = app.auth.iniciar_sesion("ana", "12345")
    libros = app.ctrl.obtener_biblioteca(usuario.id_usuario)
    sesiones = app.repo_sesiones.obtener_sesiones_por_usuario(usuario.id_usuario)
    assert libros == []
    assert sesiones == []

    acumulado = ServicioMetricasPersonal.calcular_acumulado_anual(
        sesiones, libros, datetime.now(UTC).year
    )
    assert acumulado["total_sesiones_anual"] == 0


def test_sesion_descartada_no_cuenta_ni_reaparece_al_reabrir(tmp_path):
    db = str(tmp_path / "leerjuntos.db")
    app = abrir_app(db)
    app.auth.registrar_usuario("ana@correo.com", "Ana", "12345")
    _, _, usuario = app.auth.iniciar_sesion("ana", "12345")
    libro = app.ctrl.registrar_libro(
        usuario.id_usuario, "Quijote", "Cervantes", "Novela", 200
    )
    _, _, s1 = app.manual.agregar_sesion(libro, usuario.id_usuario, 0, 50, 30)
    _, _, s2 = app.manual.agregar_sesion(libro, usuario.id_usuario, 50, 80, 20)

    assert app.ctrl.descartar_sesion(s2.id_sesion) is True

    # Se "cierra" la app y se vuelve a abrir sobre el mismo archivo
    app = abrir_app(db)
    _, _, usuario = app.auth.iniciar_sesion("ana", "12345")
    libros = app.ctrl.obtener_biblioteca(usuario.id_usuario)
    sesiones = app.repo_sesiones.obtener_sesiones(libros[0].id_libro)

    assert [s.id_sesion for s in sesiones] == [s1.id_sesion]
    assert max(s.pagina_fin for s in sesiones) == 50  # base de la página sugerida
