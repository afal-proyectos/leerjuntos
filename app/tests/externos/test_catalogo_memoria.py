import pytest
from dominio.models_datos_libro import DatosLibro
from dominio.puertos.catalogo_libros import CatalogoNoDisponible
from externos.catalogo_memoria import CatalogoMemoria

HOBBIT = DatosLibro(titulo="El Hobbit", autor="J. R. R. Tolkien", id_externo="a")
QUIJOTE = DatosLibro(titulo="Don Quijote", autor="Cervantes", id_externo="b")


def test_busca_por_titulo_o_autor_sin_distinguir_mayusculas():
    catalogo = CatalogoMemoria([HOBBIT, QUIJOTE])
    assert catalogo.buscar("hobbit") == [HOBBIT]
    assert catalogo.buscar("CERVANTES") == [QUIJOTE]
    assert catalogo.buscar("nada") == []
    assert catalogo.buscar("   ") == []


def test_puede_simular_un_catalogo_caido():
    with pytest.raises(CatalogoNoDisponible):
        CatalogoMemoria(error="sin red").buscar("x")
