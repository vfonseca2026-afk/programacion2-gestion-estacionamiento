
# Cobra cada bloque de 24 horas iniciado desde el ingreso, con un mínimo de un bloque.
# Usa la misma lógica que por_minuto.py, cambiando la unidad de un minuto a 24 horas.

from datetime import datetime, timedelta

from dominio.modalidades.modalidad_cobro import ModalidadCobro


class ModalidadDiaria(ModalidadCobro):
    """Cobra cada bloque iniciado de 24 horas, con un mínimo de un día."""

    def calcular_importe(self, ingreso: datetime, salida: datetime) -> int:
        self.validar_periodo(ingreso, salida)

        dias, resto = divmod(salida - ingreso, timedelta(days=1))
        dias_cobrados = max(1, dias + int(resto > timedelta(0)))

        return dias_cobrados * self.tarifa