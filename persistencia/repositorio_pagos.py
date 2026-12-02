
# Lee los pagos, los ordena del más reciente al más antiguo y obtiene la patente a través
# de la estadía o suscripción que originó cada pago. Entrega esos datos al servicio de consultas
# para filtrar y calcular la recaudación.

from sqlalchemy import select
from sqlalchemy.orm import Session

from persistencia.modelos import PagoModel


class RepositorioPagos:
    def __init__(self, session: Session):
        self.session = session

    def listar(self) -> list[dict]:
        consulta = select(PagoModel).order_by(
            PagoModel.fecha.desc(),
            PagoModel.id.desc(),
        )

        resultados = []

        for pago in self.session.scalars(consulta):
            origen = (
                pago.estadia
                if pago.estadia_id is not None
                else pago.suscripcion
            )

            resultados.append({
                "id": pago.id,
                "fecha": pago.fecha,
                "monto": pago.monto,
                "modalidad": pago.modalidad,
                "patente": origen.vehiculo.patente,
                "estadia_id": pago.estadia_id,
                "suscripcion_id": pago.suscripcion_id,
            })

        return resultados