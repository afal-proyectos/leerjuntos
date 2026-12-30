import os
import sys

import flet as ft

# Añadir directorio 'src' al path de Python
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(BASE, "src"))

# Rutas de datos (provisorias; la ruta definitiva en Windows se define al cerrar el proyecto)
RUTA_SQLITE = os.path.join(BASE, "data", "sqlite", "leerjuntos.db")
RUTA_JSON = os.path.join(BASE, "data")
CONTACTO_CATALOGO = "leerjuntos.app@gmail.com"
RUTA_PORTADAS = os.path.join(BASE, "data", "portadas")

from dominio.controlador_lectura import ControladorLectura
from dominio.servicio_autenticacion import ServicioAutenticacion
from dominio.servicio_gestor_grupo import GestorGrupos
from dominio.servicio_notas_sesion import ServicioNotasSesion
from externos.open_library import CatalogoOpenLibrary
from externos.portadas_locales import AlmacenPortadasLocal
from persistencia.repo_json import RepositorioJSON
from persistencia.sqlite.conexion import aplicar_migraciones
from persistencia.sqlite.libros import RepositorioLibrosSQLite
from persistencia.sqlite.notas import RepositorioNotasSQLite
from persistencia.sqlite.sesiones import RepositorioSesionesSQLite
from persistencia.sqlite.usuarios import RepositorioUsuariosSQLite
from presentacion.app_flet import ControladorUI


def main():
    print("Iniciando LeerJuntos Flet UI...")

    # 1. Base SQLite: se crea y se migra al arrancar (libros, sesiones y usuarios)
    aplicar_migraciones(RUTA_SQLITE)
    print(f"🗄️ Base de datos SQLite lista en: {RUTA_SQLITE}")

    # 2. Adaptadores de persistencia
    repo_libros = RepositorioLibrosSQLite(RUTA_SQLITE)
    repo_sesiones = RepositorioSesionesSQLite(RUTA_SQLITE)
    repo_usuarios = RepositorioUsuariosSQLite(RUTA_SQLITE)
    repo_notas = RepositorioNotasSQLite(RUTA_SQLITE)
    # Grupos y mensajes siguen en JSON hasta las fases 3 y 4
    repo_grupos = RepositorioJSON(ruta_base=RUTA_JSON)

    almacen_portadas = AlmacenPortadasLocal(RUTA_PORTADAS)

    # 3. Servicios de dominio: cada uno recibe solo los puertos que necesita
    controlador = ControladorLectura(
        repo_libros=repo_libros, repo_sesiones=repo_sesiones
    )
    servicio_auth = ServicioAutenticacion(repo_usuarios=repo_usuarios)
    servicio_notas = ServicioNotasSesion(repo_notas=repo_notas)
    gestor_grupos = GestorGrupos(repo_grupos=repo_grupos, repo_mensajes=repo_grupos)
    # Catálogo externo: solo se consulta cuando el lector pulsa "Buscar"
    catalogo = CatalogoOpenLibrary(contacto=CONTACTO_CATALOGO)

    # 4. Arrancar la app Flet
    def startup(page: ft.Page):
        page.title = "LeerJuntos"

        app_flet = ControladorUI(
            controlador=controlador,
            servicio_auth=servicio_auth,
            gestor_grupos=gestor_grupos,
            repo_usuarios=repo_usuarios,
            catalogo=catalogo,
            almacen_portadas=almacen_portadas,
            servicio_notas=servicio_notas,
        )
        app_flet.main(page)

    ft.run(startup)


if __name__ == "__main__":
    main()
