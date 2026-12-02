
# Define la clase base de las tres modalidades de cobro. Comparte dos reglas:
# la tarifa debe ser un entero positivo y las fechas de la estadía deben de formar un período válido.
# cada subclase aporta su propia fórmula en calcular_importe().

from abc import ABC, abstractmethod
from datetime import datetime


class ModalidadCobro(ABC):
    """Contrato común para calcular el cobro de una estadía."""

    def __init__(self, tarifa: int):
        self.tarifa = tarifa

    @property
    def tarifa(self) -> int:
        return self.__tarifa

    @tarifa.setter
    def tarifa(self, valor: int) -> None:
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise ValueError("La tarifa debe ser un número entero de pesos.")

        if valor <= 0:
            raise ValueError("La tarifa debe ser mayor que cero.")

        self.__tarifa = valor

    @staticmethod
    def validar_periodo(ingreso: datetime, salida: datetime) -> None:
        if not isinstance(ingreso, datetime) or not isinstance(salida, datetime):
            raise ValueError("El ingreso y la salida deben ser fechas válidas.")

        if ingreso.tzinfo is not None or salida.tzinfo is not None:
            raise ValueError("Utilice fechas locales sin zona horaria.")

        if salida < ingreso:
            raise ValueError("La salida no puede ser anterior al ingreso.")

    @abstractmethod
    def calcular_importe(self, ingreso: datetime, salida: datetime) -> int:
        """Devuelve el cobro de una estadía en pesos enteros."""
        raise NotImplementedError