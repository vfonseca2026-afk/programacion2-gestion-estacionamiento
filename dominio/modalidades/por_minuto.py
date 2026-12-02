
# Calcula el importe de una estadía por cada minuto iniciado, con un mínimo de un minuto.
# divmod() separa los minutos completos del tiempo sobrante. Si sobra tiempo, se cobra un minuto adicional.

from datetime import datetime, timedelta

from dominio.modalidades.modalidad_cobro import ModalidadCobro


class ModalidadPorMinuto(ModalidadCobro):
    """Cobra cada minuto iniciado, con un mínimo de un minuto."""

    def calcular_importe(self, ingreso: datetime, salida: datetime) -> int:
        self.validar_periodo(ingreso, salida)

        minutos, resto = divmod(salida - ingreso, timedelta(minutes=1))
        minutos_cobrados = max(1, minutos + int(resto > timedelta(0)))

        return minutos_cobrados * self.tarifa