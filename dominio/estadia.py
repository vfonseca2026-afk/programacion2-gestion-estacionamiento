
# Representa la permanencia de un vehículo en el estacionamiento.
# Al finalizar, Estadia controla cuán puede cerrarse y le pide a su modalidad
# que calcule cuánto cobrar. El servicio toma ese resultado y lo guarda.

from datetime import datetime

from dominio.modalidades.modalidad_cobro import ModalidadCobro


class Estadia:
    """Estadía que delega el cálculo en su modalidad de cobro."""

    def __init__(
        self,
        vehiculo_id: int,
        ingreso: datetime,
        modalidad: ModalidadCobro,
    ):
        if (
            isinstance(vehiculo_id, bool)
            or not isinstance(vehiculo_id, int)
            or vehiculo_id <= 0
        ):
            raise ValueError("El identificador del vehículo debe ser positivo.")

        if not isinstance(modalidad, ModalidadCobro):
            raise ValueError("Debe proporcionar una modalidad de cobro.")

        ModalidadCobro.validar_periodo(ingreso, ingreso)

        self.__vehiculo_id = vehiculo_id
        self.__ingreso = ingreso
        self.__modalidad = modalidad
        self.__salida = None
        self.__monto = None

    @property
    def vehiculo_id(self) -> int:
        return self.__vehiculo_id

    @property
    def ingreso(self) -> datetime:
        return self.__ingreso

    @property
    def modalidad(self) -> ModalidadCobro:
        return self.__modalidad

    @property
    def salida(self) -> datetime | None:
        return self.__salida

    @property
    def monto(self) -> int | None:
        return self.__monto

    @property
    def activa(self) -> bool:
        return self.__salida is None

    def finalizar(self, salida: datetime) -> int:
        if not self.activa:
            raise ValueError("La estadía ya está finalizada.")

        monto = self.__modalidad.calcular_importe(self.__ingreso, salida)

        self.__salida = salida
        self.__monto = monto
        return monto