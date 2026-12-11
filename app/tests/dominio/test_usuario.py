import pytest
from dominio.models_usuario import Usuario, calcular_apodo_clave


@pytest.mark.parametrize(
    "a, b",
    [
        ("Ana", "ANA"),
        ("Ñandú", "ñandú"),
        ("  Ana ", "ana"),  # espacios en los extremos
        ("José", "Jose\u0301"),  # 'é' compuesta vs 'e' + tilde combinada
    ],
)
def test_apodos_equivalentes_tienen_la_misma_clave(a, b):
    assert calcular_apodo_clave(a) == calcular_apodo_clave(b)


@pytest.mark.parametrize("a, b", [("Ana", "Anna"), ("José", "Jose"), ("Ana1", "Ana")])
def test_apodos_distintos_tienen_claves_distintas(a, b):
    assert calcular_apodo_clave(a) != calcular_apodo_clave(b)


def test_usuario_expone_su_apodo_clave():
    usuario = Usuario(email="a@a.cl", apodo="Ñandú", clave_hash="h")
    assert usuario.apodo_clave == "ñandú"
