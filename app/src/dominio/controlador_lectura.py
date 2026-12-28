from dominio.calcular_proyecciones import CalculadorProyecciones
from dominio.models_libro import Libro, es_url_portada_valida
from dominio.models_sesion import EstadoSesion, SesionLectura
from dominio.puertos.repositorio_libros import RepositorioLibros
from dominio.puertos.repositorio_sesiones import RepositorioSesiones
from dominio.servicio_metricaslibro import ServicioMetricasLibro

MENSAJE_PORTADA = "La URL de la portada debe empezar con https://."


class ControladorLectura:
    """
    Controlador central de la Capa de Dominio.
    Coordina la interacción entre la UI, los modelos, los servicios de cálculo y el repositorio.
    """

    def __init__(
        self, repo_libros: RepositorioLibros, repo_sesiones: RepositorioSesiones
    ):
        self.repo_libros = repo_libros
        self.repo_sesiones = repo_sesiones

    def registrar_libro(
        self,
        usuario_id: str,
        titulo: str,
        autor: str,
        genero: str,
        total_paginas: int,
        portada_url: str | None = None,
    ) -> Libro:
        portada_url = (portada_url or "").strip()
        if not es_url_portada_valida(portada_url):
            raise ValueError(MENSAJE_PORTADA)

        libro = Libro(
            usuario_id=usuario_id,
            titulo=titulo,
            autor=autor,
            genero=genero,
            total_paginas=total_paginas,
            portada_url=portada_url,
        )

        self.repo_libros.guardar_libro(libro)
        return libro

    def obtener_biblioteca(self, usuario_id: str) -> list[Libro]:
        return self.repo_libros.obtener_libros(usuario_id)

    def descartar_sesion(self, id_sesion: str) -> bool:
        """Descarta (borrado lógico) una sesión registrada por error."""
        return self.repo_sesiones.borrar_sesion(id_sesion)

    def iniciar_sesion_lectura(
        self, libro_id: str, usuario_id: str, pagina_inicio: int
    ) -> SesionLectura:
        sesion = SesionLectura(
            libro_id=libro_id,
            usuario_id=usuario_id,
            pagina_inicio=pagina_inicio,
        )
        sesion.iniciar()
        return sesion

    def finalizar_y_guardar_sesion(
        self, sesion: SesionLectura, pagina_fin: int
    ) -> dict[str, object]:
        libro = self.repo_libros.obtener_libro_por_id(sesion.libro_id)
        if not libro:
            raise ValueError("El libro de esta sesión ya no está en tu biblioteca.")
            # Las páginas no pueden superar el total del libro (se valida antes de tocar la sesión)
        if sesion.pagina_inicio > libro.total_paginas:
            raise ValueError(
                f"La página inicial no puede superar el total del libro ({libro.total_paginas})."
            )
        if pagina_fin > libro.total_paginas:
            raise ValueError(
                f"La página final no puede superar el total del libro ({libro.total_paginas})."
            )
        # Transición de estado en la entidad
        sesion.detener(pagina_fin)

        # Cálculo de métricas
        metricas = ServicioMetricasLibro.calcular_metricas_sesion(sesion, libro)

        # Transición a GUARDADA y persistencia
        sesion.estado = EstadoSesion.GUARDADA
        self.repo_sesiones.registrar_sesion(sesion)

        # Proyección de finalización actualizada
        sesiones_historia = self.repo_sesiones.obtener_sesiones(libro.id_libro)
        proyeccion = CalculadorProyecciones.estimar_tiempo_restante(
            libro, sesiones_historia, pagina_fin
        )

        return {
            "sesion_id": sesion.id_sesion,
            "metricas_sesion": metricas,
            "proyeccion": proyeccion,
        }

    def editar_libro(self, libro: Libro) -> bool:
        """Edita el libro. Rechaza (ValueError) un total de páginas menor a la página
        más avanzada ya leída. Devuelve False si el libro no existe o está borrado."""
        if not es_url_portada_valida(libro.portada_url):
            raise ValueError(MENSAJE_PORTADA)
        sesiones = self.repo_sesiones.obtener_sesiones(libro.id_libro)
        mas_avanzada = max(
            (s.pagina_fin for s in sesiones if s.pagina_fin is not None), default=0
        )
        if libro.total_paginas < mas_avanzada:
            raise ValueError(
                f"El total de páginas no puede ser menor a la página más "
                f"avanzada ya leída ({mas_avanzada})."
            )
        return self.repo_libros.editar_libro(libro)

    def borrar_libro(self, id_libro: str) -> bool:
        return self.repo_libros.borrar_libro(id_libro)
