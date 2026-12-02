
# Representa 30 días de cobertura para un vehículo. Guarda el ID del vehículo y el inicio,
# calcula el término y permite responder dos preguntas distintas: ¿Esta fecha está cubierta?
# y ¿Estos dos periodos se cruzan?


from datetime import datetime, timedelta


class Suscripcion:
    """Período de cobertura mensual asociado a un vehículo."""

    def __init__(self, vehiculo_id: int, inicio: datetime):
        self.vehiculo_id = vehiculo_id
        self.inicio = inicio

    @property
    def vehiculo_id(self) -> int:
        return self.__vehiculo_id

    @vehiculo_id.setter
    def vehiculo_id(self, valor: int) -> None:
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise ValueError("El identificador del vehículo debe ser entero.")

        if valor <= 0:
            raise ValueError("El identificador del vehículo debe ser positivo.")

        self.__vehiculo_id = valor

    @property
    def inicio(self) -> datetime:
        return self.__inicio

    @inicio.setter
    def inicio(self, valor: datetime) -> None:
        self.validar_fecha(valor)

        if valor > datetime.max - timedelta(days=30):
            raise ValueError("La fecha no permite un período de 30 días.")

        self.__inicio = valor

    @property
    def fin(self) -> datetime:
        return self.__inicio + timedelta(days=30)

    @staticmethod
    def validar_fecha(valor: datetime) -> None:
        if not isinstance(valor, datetime):
            raise ValueError("Debe proporcionar una fecha válida.")

        if valor.tzinfo is not None:
            raise ValueError("Utilice fechas locales sin zona horaria.")

    def esta_vigente(self, fecha: datetime) -> bool:
        self.validar_fecha(fecha)
        return self.inicio <= fecha < self.fin

    def se_superpone_con(self, otra: "Suscripcion") -> bool:
        if not isinstance(otra, Suscripcion):
            raise ValueError("Debe proporcionar otra suscripción.")

        return (
            self.vehiculo_id == otra.vehiculo_id
            and self.inicio < otra.fin
            and otra.inicio < self.fin
        )