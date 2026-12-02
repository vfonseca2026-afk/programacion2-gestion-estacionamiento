
# Calcula cuánto cobrar al salir por una estadía que ya tiene cobertura mensual.
# La tarifa es el precio de contratar la suscripción. El $0 es el cobro adicional de esa salida.

from datetime import datetime

from dominio.modalidades.modalidad_cobro import ModalidadCobro


class ModalidadMensual(ModalidadCobro):
    """Calcula el cobro adicional de una estadía cubierta por suscripción."""

    def calcular_importe(self, ingreso: datetime, salida: datetime) -> int:
        self.validar_periodo(ingreso, salida)
        return 0