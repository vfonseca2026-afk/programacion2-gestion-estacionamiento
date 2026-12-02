
# Comprueba si existe el vehículo, busca si un período se cruza con otro
# y encuentra la suscripción vigente en una fecha. También agrega el pago de una salida cuando el servicio
# ya calculó que corresponde.

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from persistencia.modelos import (
    PagoModel,
    SuscripcionModel,
    VehiculoModel,
)


class RepositorioSuscripciones:
    def __init__(self, session: Session):
        self.session = session

    def existe_vehiculo(self, vehiculo_id: int) -> bool:
        return self.session.get(VehiculoModel, vehiculo_id) is not None

    def hay_superposicion(
        self,
        vehiculo_id: int,
        inicio: datetime,
        fin: datetime,
    ) -> bool:
        consulta = select(SuscripcionModel.id).where(
            SuscripcionModel.vehiculo_id == vehiculo_id,
            SuscripcionModel.inicio < fin,
            SuscripcionModel.fin > inicio,
        )
        return self.session.scalar(consulta.limit(1)) is not None

    def buscar_vigente(
        self, vehiculo_id: int, fecha: datetime
    ) -> SuscripcionModel | None:
        consulta = select(SuscripcionModel).where(
            SuscripcionModel.vehiculo_id == vehiculo_id,
            SuscripcionModel.inicio <= fecha,
            SuscripcionModel.fin > fecha,
        )
        return self.session.scalar(consulta)

    def agregar_con_pago(
        self,
        vehiculo_id: int,
        inicio: datetime,
        fin: datetime,
        tarifa: int,
        fecha_pago: datetime,
    ) -> SuscripcionModel:
        suscripcion = SuscripcionModel(
            vehiculo_id=vehiculo_id,
            inicio=inicio,
            fin=fin,
            tarifa=tarifa,
        )
        self.session.add(suscripcion)
        self.session.flush()

        pago = PagoModel(
            fecha=fecha_pago,
            monto=tarifa,
            modalidad="mensual",
            suscripcion_id=suscripcion.id,
        )
        self.session.add(pago)
        self.session.flush()

        return suscripcion