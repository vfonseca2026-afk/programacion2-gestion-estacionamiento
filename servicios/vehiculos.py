
# Registrar() crea un objeto vehiculo para validad los datos y normalizar la patente.
# Luego comprueba que la patente esté disponible, guarda el vehículo y confirma la operación.
# listar() devuelve los vehículos registrados.

from sqlalchemy.exc import IntegrityError

from dominio.vehiculo import Vehiculo
from persistencia.base_datos import SessionLocal
from persistencia.repositorio_vehiculos import RepositorioVehiculos


class ServicioVehiculos:
    def __init__(self, fabrica_sesiones=SessionLocal):
        self.fabrica_sesiones = fabrica_sesiones

    @staticmethod
    def a_diccionario(vehiculo) -> dict:
        return {
            "id": vehiculo.id,
            "patente": vehiculo.patente,
            "responsable": vehiculo.responsable,
            "contacto": vehiculo.contacto,
        }

    def registrar(
        self, patente: str, responsable: str, contacto: str
    ) -> dict:
        datos = Vehiculo(patente, responsable, contacto)

        with self.fabrica_sesiones() as session:
            try:
                repositorio = RepositorioVehiculos(session)

                if repositorio.buscar_por_patente(datos.patente):
                    raise ValueError("La patente ya está registrada.")

                vehiculo = repositorio.agregar(
                    datos.patente,
                    datos.responsable,
                    datos.contacto,
                )
                resultado = self.a_diccionario(vehiculo)
                session.commit()
                return resultado

            except IntegrityError as error:
                session.rollback()
                raise ValueError(
                    "No se pudo registrar: la patente ya existe "
                    "o los datos incumplen una restricción."
                ) from error

            except Exception:
                session.rollback()
                raise

    def listar(self) -> list[dict]:
        with self.fabrica_sesiones() as session:
            repositorio = RepositorioVehiculos(session)
            return [
                self.a_diccionario(vehiculo)
                for vehiculo in repositorio.listar()
            ]