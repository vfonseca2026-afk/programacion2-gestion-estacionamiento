from datetime import datetime

from dominio.modalidades.modalidad_cobro import ModalidadCobro


class ModalidadMensual(ModalidadCobro):
    """Calcula el cobro adicional de una estadía cubierta por suscripción."""

    def calcular_importe(self, ingreso: datetime, salida: datetime) -> int:
        self.validar_periodo(ingreso, salida)
        return 0