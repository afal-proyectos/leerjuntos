import pytest
from externos.portadas_locales import MAX_BYTES, AlmacenPortadasLocal

JPG = b"\xff\xd8\xff\xe0" + b"0" * 20
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 20
WEBP = b"RIFF\x00\x00\x00\x00WEBP" + b"0" * 20


def almacen(tmp_path, estado=200, cuerpo=JPG, error=None, llamadas=None):
    def descarga(url, cabeceras, espera, max_bytes):
        if llamadas is not None:
            llamadas.append((url, cabeceras, espera, max_bytes))
        if error:
            raise error
        return estado, cuerpo

    return AlmacenPortadasLocal(str(tmp_path / "portadas"), descarga=descarga)


@pytest.mark.parametrize(
    "cuerpo, extension", [(JPG, "jpg"), (PNG, "png"), (WEBP, "webp")]
)
def test_guarda_la_imagen_con_la_extension_segun_su_contenido(
    tmp_path, cuerpo, extension
):
    a = almacen(tmp_path, cuerpo=cuerpo)

    ruta = a.guardar("l1", "https://x.cl/portada")

    assert ruta == str(tmp_path / "portadas" / f"l1.{extension}")
    assert (tmp_path / "portadas" / f"l1.{extension}").read_bytes() == cuerpo
    assert a.obtener("l1") == ruta


def test_el_nombre_no_depende_de_la_url(tmp_path):
    a = almacen(tmp_path)
    ruta = a.guardar("l1", "https://x.cl/../../etc/passwd.png")
    assert ruta == str(tmp_path / "portadas" / "l1.jpg")


def test_la_solicitud_lleva_user_agent_tiempo_y_tamano_maximo(tmp_path):
    llamadas = []
    almacen(tmp_path, llamadas=llamadas).guardar("l1", "https://x.cl/p.jpg")
    ((url, cabeceras, espera, max_bytes),) = llamadas
    assert url == "https://x.cl/p.jpg"
    assert "LeerJuntos" in cabeceras["User-Agent"]
    assert 0 < espera <= 30 and max_bytes == MAX_BYTES


@pytest.mark.parametrize(
    "url",
    ["http://x.cl/p.jpg", "ftp://x.cl/p.jpg", "javascript:alert(1)", "", "https://"],
)
def test_solo_se_descarga_por_https(tmp_path, url):
    llamadas = []
    assert almacen(tmp_path, llamadas=llamadas).guardar("l1", url) is None
    assert llamadas == []


@pytest.mark.parametrize(
    "kwargs",
    [
        {"cuerpo": b"<html>no soy una imagen</html>"},
        {"estado": 404, "cuerpo": b""},
        {"estado": 500, "cuerpo": JPG},
        {"cuerpo": JPG + b"0" * MAX_BYTES},  # supera el tamaño máximo
        {"error": OSError("sin red")},
        {"error": TimeoutError()},
    ],
    ids=["no_imagen", "404", "500", "muy_grande", "sin_red", "timeout"],
)
def test_los_fallos_devuelven_none_sin_guardar_nada(tmp_path, kwargs):
    a = almacen(tmp_path, **kwargs)
    assert a.guardar("l1", "https://x.cl/p.jpg") is None
    assert a.obtener("l1") is None


@pytest.mark.parametrize("id_libro", ["../x", "a/b", "", "a b"])
def test_un_id_inseguro_no_escribe_nada(tmp_path, id_libro):
    llamadas = []
    a = almacen(tmp_path, llamadas=llamadas)
    assert a.guardar(id_libro, "https://x.cl/p.jpg") is None
    assert a.obtener(id_libro) is None
    assert llamadas == []


def test_guardar_de_nuevo_reemplaza_la_imagen_anterior(tmp_path):
    carpeta = tmp_path / "portadas"
    almacen(tmp_path, cuerpo=PNG).guardar("l1", "https://x.cl/a")
    almacen(tmp_path, cuerpo=JPG).guardar("l1", "https://x.cl/b")
    assert sorted(p.name for p in carpeta.iterdir()) == ["l1.jpg"]


def test_quitar_borra_la_portada_y_obtener_devuelve_none(tmp_path):
    a = almacen(tmp_path)
    a.guardar("l1", "https://x.cl/p.jpg")
    a.quitar("l1")
    assert a.obtener("l1") is None
    a.quitar("l1")  # quitar de nuevo no falla
