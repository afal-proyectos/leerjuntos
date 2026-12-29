from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import pytest
from dominio.models_usuario import Usuario
from dominio.puertos.repositorio_libros import RepositorioLibros
from dominio.puertos.repositorio_notas import RepositorioNotas
from dominio.puertos.repositorio_sesiones import RepositorioSesiones
from dominio.puertos.repositorio_usuarios import RepositorioUsuarios
from persistencia.memoria.libros import RepositorioLibrosMemoria
from persistencia.memoria.notas import RepositorioNotasMemoria
from persistencia.memoria.sesiones import RepositorioSesionesMemoria
from persistencia.memoria.usuarios import RepositorioUsuariosMemoria
from persistencia.sqlite.conexion import aplicar_migraciones, transaccion
from persistencia.sqlite.libros import RepositorioLibrosSQLite
from persistencia.sqlite.notas import RepositorioNotasSQLite
from persistencia.sqlite.sesiones import RepositorioSesionesSQLite
from persistencia.sqlite.usuarios import RepositorioUsuariosSQLite


class RelojFalso:
    """Avanza un minuto en cada lectura: updated_at siempre cambia entre operaciones."""

    def __init__(self):
        self._t = datetime(2026, 1, 1, tzinfo=UTC)

    def __call__(self):
        self._t += timedelta(minutes=1)
        return self._t


@dataclass
class Repos:
    """Los repositorios de un mismo almacenamiento (memoria o SQLite)."""

    libros: RepositorioLibros
    sesiones: RepositorioSesiones
    usuarios: RepositorioUsuarios
    notas: RepositorioNotas
    db_path: str | None = None  # solo SQLite


def _crear_memoria() -> Repos:
    libros = RepositorioLibrosMemoria()
    sesiones = RepositorioSesionesMemoria(repo_libros=libros)
    return Repos(
        libros=libros,
        sesiones=sesiones,
        usuarios=RepositorioUsuariosMemoria(),
        notas=RepositorioNotasMemoria(sesiones),
    )


def _crear_sqlite(tmp_path) -> Repos:
    ruta = str(tmp_path / "contrato.db")
    aplicar_migraciones(ruta)
    reloj = RelojFalso()
    return Repos(
        libros=RepositorioLibrosSQLite(ruta, reloj=reloj),
        sesiones=RepositorioSesionesSQLite(ruta, reloj=reloj),
        usuarios=RepositorioUsuariosSQLite(ruta, reloj=reloj),
        notas=RepositorioNotasSQLite(ruta, reloj=reloj),
        db_path=ruta,
    )


def _agregar_lectores(repos: Repos) -> Repos:
    """Deja inscritos a u1 (Ana) y u2 (Beto): SQLite exige que el usuario exista."""
    for id_usuario, apodo in (("u1", "Ana"), ("u2", "Beto")):
        repos.usuarios.guardar_usuario(
            Usuario(
                id_usuario=id_usuario,
                email=f"{id_usuario}@correo.com",
                apodo=apodo,
                clave_hash="hash",
            )
        )
    return repos


@pytest.fixture(params=["memoria", "sqlite"])
def repos(request, tmp_path):
    """Pruebas de contrato: cada prueba corre contra memoria y contra SQLite."""
    return _crear_memoria() if request.param == "memoria" else _crear_sqlite(tmp_path)


@pytest.fixture
def lectores(repos):
    """Como `repos`, con los usuarios u1 y u2 ya registrados."""
    return _agregar_lectores(repos)


@pytest.fixture
def sqlite(tmp_path):
    """Solo SQLite, para lo propio del adaptador (updated_at, deleted_at, fechas)."""
    return _crear_sqlite(tmp_path)


@pytest.fixture
def sqlite_lectores(sqlite):
    return _agregar_lectores(sqlite)


@pytest.fixture
def fila():
    """Consulta directa a la tabla (devuelve una fila), para comprobar lo que el puerto no expone."""

    def consultar(db_path, sql, params=()):
        with transaccion(db_path) as conn:
            return conn.execute(sql, params).fetchone()

    return consultar
