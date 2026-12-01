"""Carga transaccional de datos ficticios. Ejecutar desde la raíz del proyecto."""

from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from dominio.estadia import Estadia
from dominio.modalidades.diaria import ModalidadDiaria
from dominio.modalidades.mensual import ModalidadMensual
from dominio.modalidades.por_minuto import ModalidadPorMinuto
from dominio.suscripcion import Suscripcion
from dominio.vehiculo import Vehiculo
from persistencia.base_datos import SessionLocal, inicializar_base
from persistencia.modelos import (
    EstadiaModel, PagoModel, SuscripcionModel, VehiculoModel,
)


PATENTES = ("DEMO01", "DEMO02", "DEMO03", "DEMO04")


def cargar_ejemplos(fabrica_sesiones=SessionLocal, referencia=None):
    ahora = datetime.now().replace(microsecond=0) if referencia is None else referencia
    Suscripcion.validar_fecha(ahora)

    with fabrica_sesiones() as session:
        try:
            session.connection().exec_driver_sql("BEGIN IMMEDIATE")
            existente = session.scalar(
                select(VehiculoModel.id)
                .where(VehiculoModel.patente.in_(PATENTES)).limit(1)
            )
            if existente is not None:
                raise ValueError(
                    "Ya existe alguna patente DEMO01-DEMO04. "
                    "No se agregó ni modificó ningún registro."
                )

            vehiculos = []
            for numero, patente in enumerate(PATENTES, 1):
                datos = Vehiculo(patente, f"Responsable ficticio {numero}",
                                 f"demo{numero}@example.com")
                vehiculo = VehiculoModel(patente=datos.patente,
                                        responsable=datos.responsable,
                                        contacto=datos.contacto)
                session.add(vehiculo)
                vehiculos.append(vehiculo)
            session.flush()

            def suscribir(vehiculo, inicio):
                datos = Suscripcion(vehiculo.id, inicio)
                tarifa = ModalidadMensual(50000).tarifa
                registro = SuscripcionModel(vehiculo_id=vehiculo.id,
                    inicio=datos.inicio, fin=datos.fin, tarifa=tarifa)
                session.add(registro)
                session.flush()
                session.add(PagoModel(fecha=inicio, monto=tarifa,
                    modalidad="mensual", suscripcion_id=registro.id))
                return registro

            vigente = suscribir(vehiculos[2], ahora - timedelta(days=1))
            vencida = suscribir(vehiculos[3], ahora - timedelta(days=31))

            def crear_estadia(vehiculo, inicio, fin, nombre, modalidad,
                              suscripcion=None):
                if suscripcion is not None:
                    if not suscripcion.inicio <= inicio < suscripcion.fin:
                        raise ValueError("El ejemplo mensual debe comenzar con cobertura.")
                datos = Estadia(vehiculo.id, inicio, modalidad)
                if fin is not None:
                    datos.finalizar(fin)
                registro = EstadiaModel(vehiculo_id=vehiculo.id,
                    ingreso=inicio, salida=datos.salida, monto=datos.monto,
                    modalidad=nombre, tarifa=modalidad.tarifa,
                    suscripcion_id=None if suscripcion is None else suscripcion.id)
                session.add(registro)
                session.flush()
                if datos.monto is not None and datos.monto > 0:
                    session.add(PagoModel(fecha=fin, monto=datos.monto,
                        modalidad=nombre, estadia_id=registro.id))

            crear_estadia(vehiculos[0], ahora - timedelta(days=2),
                ahora - timedelta(days=2) + timedelta(seconds=70),
                "minuto", ModalidadPorMinuto(30))
            crear_estadia(vehiculos[1], ahora - timedelta(days=3),
                ahora - timedelta(days=2) + timedelta(minutes=1),
                "diaria", ModalidadDiaria(10000))
            crear_estadia(vehiculos[2], ahora - timedelta(hours=1), None,
                "mensual", ModalidadMensual(50000), vigente)
            crear_estadia(vehiculos[3], vencida.fin - timedelta(hours=1),
                vencida.fin + timedelta(hours=1),
                "mensual", ModalidadMensual(50000), vencida)
            session.commit()
            return {"vehiculos": 4, "suscripciones": 2, "estadias": 4,
                    "pagos": 4, "recaudacion_ejemplos": 120060}
        except Exception:
            session.rollback()
            raise


if __name__ == "__main__":
    try:
        inicializar_base()
        resultado = cargar_ejemplos()
        print("Datos ficticios agregados:", resultado)
        print("Los registros anteriores se conservaron. Abra main.py.")
    except ValueError as error:
        print(error)
        raise SystemExit(1)
    except SQLAlchemyError as error:
        print("No se pudo cargar el ejemplo; la transacción fue revertida.")
        raise SystemExit(1) from error
