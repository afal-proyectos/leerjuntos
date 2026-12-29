import pytest
from dominio.models_nota import MAX_CARACTERES_NOTA, NotaSesion


def nota(texto="Una idea"):
    return NotaSesion(sesion_id="s1", usuario_id="u1", texto=texto)


def test_genera_un_id_distinto_para_cada_nota():
    assert nota().id_nota != nota().id_nota


def test_limpia_los_espacios_de_los_extremos():
    assert nota("  dos  palabras \n").texto == "dos  palabras"


@pytest.mark.parametrize("texto", ["", "   \n\t", None])
def test_rechaza_un_texto_vacio(texto):
    with pytest.raises(ValueError, match="vacía"):
        nota(texto)


def test_el_maximo_se_mide_despues_de_limpiar():
    justo = "a" * MAX_CARACTERES_NOTA
    assert nota(f"  {justo}  ").texto == justo
    with pytest.raises(ValueError, match="2000"):
        nota(justo + "a")


def test_cambiar_texto_aplica_las_mismas_reglas_y_conserva_el_anterior():
    n = nota("original")
    for malo in ("  ", "a" * (MAX_CARACTERES_NOTA + 1)):
        with pytest.raises(ValueError):
            n.cambiar_texto(malo)
    assert n.texto == "original"

    n.cambiar_texto("  nuevo ")
    assert n.texto == "nuevo"


def test_el_texto_no_se_puede_asignar_sin_validar():
    with pytest.raises(AttributeError):
        nota().texto = ""
