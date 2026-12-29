import math
from dataclasses import dataclass
from enum import Enum


class UnidadPosicion(Enum):
    PAGINA = "PAGINA"
    PORCENTAJE = "PORCENTAJE"


def _es_numero(valor) -> bool:
    # bool es subclase de int en Python: se excluye a propósito
    return (
        isinstance(valor, (int, float))
        and not isinstance(valor, bool)
        and math.isfinite(valor)
    )


@dataclass(frozen=True)
class PosicionDeLectura:
    """Objeto de valor: un punto dentro de un libro.

    `total` es el total de páginas de la edición, si se conoce. Las reglas están
    especificadas en contrato/vectores/posicion_de_lectura.json.
    """

    valor: int | float
    unidad: UnidadPosicion
    total: int | None = None

    def __post_init__(self):
        if not isinstance(self.unidad, UnidadPosicion):
            raise ValueError("Unidad de posición desconocida.")
        if not _es_numero(self.valor) or self.valor < 0:
            raise ValueError("La posición debe ser un número igual o mayor a cero.")
        if self.total is not None and (
            not _es_numero(self.total) or self.total <= 0 or self.total % 1 != 0
        ):
            raise ValueError("El total de páginas debe ser un entero mayor a cero.")

        if self.unidad is UnidadPosicion.PORCENTAJE:
            if self.valor > 100:
                raise ValueError("El porcentaje no puede superar 100.")
        else:
            if self.valor % 1 != 0:
                raise ValueError("La página debe ser un número entero.")
            if self.total is not None and self.valor > self.total:
                raise ValueError("La página no puede superar el total del libro.")

    def como_porcentaje(self) -> float | None:
        """Porcentaje sin redondear; None si es una página y no se conoce el total."""
        if self.unidad is UnidadPosicion.PORCENTAJE:
            return self.valor
        if self.total is None:
            return None
        return self.valor / self.total * 100
