
# contratar(): Valida el período, comprueba que el vehículo exista y busca superposiciones.
# Si puede contratarse, guarda la suscripción y su pago en una sola transacción. Si falla una parte,
# revierte la operación completa.

from datetime import datetime

from sqlalchemy.exc import IntegrityError

from dominio.modalidades.mensual import ModalidadMensual
from dominio.suscripcion import Suscripcion
from persistencia.base_datos import SessionLocal
from persistencia.repositorio_suscripciones import RepositorioSuscripciones


class ServicioSuscripciones:
    def __init__(self, fabrica_sesiones=SessionLocal):
        self.fabrica_sesiones = fabrica_sesiones

    def contratar(
        self,
        vehiculo_id: int,
        inicio: datetime,
        tarifa: int,
        fecha_pago: datetime | None = None,
    ) -> dict:
        datos = Suscripcion(vehiculo_id, inicio)
        modalidad = ModalidadMensual(tarifa)

        if fecha_pago is None:
            fecha_pago = datetime.now()

        Suscripcion.validar_fecha(fecha_pago)

        with self.fabrica_sesiones() as session:
            try:
                # Reserva la escritura antes de comprobar superposiciones.
                # Otra contratación debe esperar a que termine esta operación.
                session.connection().exec_driver_sql("BEGIN IMMEDIATE")

                repositorio = RepositorioSuscripciones(session)

                if not repositorio.existe_vehiculo(vehiculo_id):
                    raise ValueError("El vehículo no está registrado.")

                if repositorio.hay_superposicion(
                    vehiculo_id, datos.inicio, datos.fin
                ):
                    raise ValueError(
                        "El vehículo ya tiene una suscripción "
                        "que se superpone con ese período."
                    )

                suscripcion = repositorio.agregar_con_pago(
                    vehiculo_id=vehiculo_id,
                    inicio=datos.inicio,
                    fin=datos.fin,
                    tarifa=modalidad.tarifa,
                    fecha_pago=fecha_pago,
                )

                resultado = {
                    "id": suscripcion.id,
                    "vehiculo_id": vehiculo_id,
                    "inicio": datos.inicio,
                    "fin": datos.fin,
                    "tarifa": modalidad.tarifa,
                }

                session.commit()
                return resultado

            except IntegrityError as error:
                session.rollback()
                raise ValueError(
                    "No se pudo guardar la suscripción y su pago "
                    "por una restricción de los datos."
                ) from error

            except Exception:
                session.rollback()
                raise