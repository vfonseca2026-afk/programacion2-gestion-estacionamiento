
# Busca vehículos por patente o ID, los lista y agrega nuevos registros. Recibe la patente ya normalizada.
# El servicio usa la busqueda para decidir si rechaza un duplicado.


from sqlalchemy import select
from sqlalchemy.orm import Session

from persistencia.modelos import VehiculoModel


class RepositorioVehiculos:
    def __init__(self, session: Session):
        self.session = session

    def buscar_por_patente(self, patente: str) -> VehiculoModel | None:
        consulta = select(VehiculoModel).where(
            VehiculoModel.patente == patente
        )
        return self.session.scalar(consulta)

    def obtener(self, vehiculo_id: int) -> VehiculoModel | None:
        return self.session.get(VehiculoModel, vehiculo_id)

    def listar(self) -> list[VehiculoModel]:
        consulta = select(VehiculoModel).order_by(VehiculoModel.patente)
        return list(self.session.scalars(consulta))

    def agregar(
        self, patente: str, responsable: str, contacto: str
    ) -> VehiculoModel:
        vehiculo = VehiculoModel(
            patente=patente,
            responsable=responsable,
            contacto=contacto,
        )
        self.session.add(vehiculo)
        self.session.flush()
        return vehiculo