
# Busca estadías por ID, comprueba si un vehículo tiene una activa, registra ingresos y lista
# estadías. También agrega el pago de una salida cuando el servicio ya calculó que corresponde.

from sqlalchemy import select
from sqlalchemy.orm import Session

from persistencia.modelos import EstadiaModel, PagoModel


class RepositorioEstadias:
    def __init__(self, session: Session):
        self.session = session

    def obtener(self, estadia_id: int) -> EstadiaModel | None:
        return self.session.get(EstadiaModel, estadia_id)

    def buscar_activa(self, vehiculo_id: int) -> EstadiaModel | None:
        consulta = select(EstadiaModel).where(
            EstadiaModel.vehiculo_id == vehiculo_id,
            EstadiaModel.salida.is_(None),
        )
        return self.session.scalar(consulta)

    def agregar(self, **datos) -> EstadiaModel:
        estadia = EstadiaModel(**datos)
        self.session.add(estadia)
        self.session.flush()
        return estadia

    def agregar_pago(self, estadia, fecha) -> None:
        pago = PagoModel(
            fecha=fecha,
            monto=estadia.monto,
            modalidad=estadia.modalidad,
            estadia_id=estadia.id,
        )
        self.session.add(pago)
        self.session.flush()

    def listar(self, solo_activas=False) -> list[EstadiaModel]:
        consulta = select(EstadiaModel)

        if solo_activas:
            consulta = consulta.where(EstadiaModel.salida.is_(None))

        consulta = consulta.order_by(
            EstadiaModel.ingreso.desc(),
            EstadiaModel.id.desc(),
        )
        return list(self.session.scalars(consulta))