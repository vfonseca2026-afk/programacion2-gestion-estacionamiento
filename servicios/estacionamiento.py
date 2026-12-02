
# Registrar_ingreso(): Comprueba que el vehículo exista y que no tenga una estadía activa.
# Si encuentra una suscripción vigente, asigna la modalidad mensual.
# registrar_salida(): reconstruye la modalidad guardada, llama a Estadia.finalizar() y confirma
# la salida con su pago cuando corresponde. presentes() consulta las estadías activas e hitorial()
# permite filtrarlas junto con las ya cerradas.

from datetime import datetime

from sqlalchemy.exc import IntegrityError

from dominio.estadia import Estadia
from dominio.modalidades.diaria import ModalidadDiaria
from dominio.modalidades.mensual import ModalidadMensual
from dominio.modalidades.por_minuto import ModalidadPorMinuto
from dominio.suscripcion import Suscripcion
from persistencia.base_datos import SessionLocal
from persistencia.repositorio_estadias import RepositorioEstadias
from persistencia.repositorio_suscripciones import RepositorioSuscripciones
from persistencia.repositorio_vehiculos import RepositorioVehiculos


MODALIDADES = {
    "minuto": ModalidadPorMinuto,
    "diaria": ModalidadDiaria,
    "mensual": ModalidadMensual,
}


class ServicioEstacionamiento:
    def __init__(
        self,
        fabrica_sesiones=SessionLocal,
        tarifa_minuto=30,
        tarifa_diaria=10000,
    ):
        self.fabrica_sesiones = fabrica_sesiones
        self.tarifas = {
            "minuto": ModalidadPorMinuto(tarifa_minuto).tarifa,
            "diaria": ModalidadDiaria(tarifa_diaria).tarifa,
        }

    @staticmethod
    def a_diccionario(estadia) -> dict:
        return {
            "id": estadia.id,
            "vehiculo_id": estadia.vehiculo_id,
            "patente": estadia.vehiculo.patente,
            "ingreso": estadia.ingreso,
            "salida": estadia.salida,
            "modalidad": estadia.modalidad,
            "tarifa": estadia.tarifa,
            "monto": estadia.monto,
            "suscripcion_id": estadia.suscripcion_id,
        }

    def registrar_ingreso(
        self,
        vehiculo_id: int,
        modalidad: str,
        fecha: datetime | None = None,
    ) -> dict:
        fecha = datetime.now() if fecha is None else fecha
        Suscripcion.validar_fecha(fecha)

        if modalidad not in self.tarifas:
            raise ValueError("Seleccione modalidad por minuto o diaria.")

        if (
            isinstance(vehiculo_id, bool)
            or not isinstance(vehiculo_id, int)
            or vehiculo_id <= 0
        ):
            raise ValueError("Seleccione un vehículo válido.")

        with self.fabrica_sesiones() as session:
            try:
                session.connection().exec_driver_sql("BEGIN IMMEDIATE")

                vehiculos = RepositorioVehiculos(session)
                estadias = RepositorioEstadias(session)
                suscripciones = RepositorioSuscripciones(session)

                if vehiculos.obtener(vehiculo_id) is None:
                    raise ValueError("El vehículo no está registrado.")

                if estadias.buscar_activa(vehiculo_id):
                    raise ValueError("El vehículo ya está dentro.")

                suscripcion = suscripciones.buscar_vigente(
                    vehiculo_id, fecha
                )

                modalidad_aplicada = modalidad
                tarifa = self.tarifas[modalidad]
                suscripcion_id = None

                if suscripcion is not None:
                    modalidad_aplicada = "mensual"
                    tarifa = suscripcion.tarifa
                    suscripcion_id = suscripcion.id

                estadia = estadias.agregar(
                    vehiculo_id=vehiculo_id,
                    ingreso=fecha,
                    modalidad=modalidad_aplicada,
                    tarifa=tarifa,
                    suscripcion_id=suscripcion_id,
                )

                resultado = self.a_diccionario(estadia)
                session.commit()
                return resultado

            except IntegrityError as error:
                session.rollback()
                raise ValueError(
                    "No se pudo registrar el ingreso. "
                    "Compruebe que el vehículo no tenga otra estadía activa."
                ) from error

            except Exception:
                session.rollback()
                raise

    def registrar_salida(
        self,
        estadia_id: int,
        fecha: datetime | None = None,
        fecha_pago: datetime | None = None,
    ) -> dict:
        fecha = datetime.now() if fecha is None else fecha
        fecha_pago = datetime.now() if fecha_pago is None else fecha_pago
        Suscripcion.validar_fecha(fecha)
        Suscripcion.validar_fecha(fecha_pago)

        with self.fabrica_sesiones() as session:
            try:
                session.connection().exec_driver_sql("BEGIN IMMEDIATE")
                repositorio = RepositorioEstadias(session)
                registro = repositorio.obtener(estadia_id)

                if registro is None:
                    raise ValueError("La estadía no existe.")

                if registro.salida is not None:
                    raise ValueError("La estadía ya está finalizada.")

                modalidad = MODALIDADES[registro.modalidad](
                    registro.tarifa
                )
                estadia = Estadia(
                    registro.vehiculo_id,
                    registro.ingreso,
                    modalidad,
                )

                registro.monto = estadia.finalizar(fecha)
                registro.salida = estadia.salida

                if registro.monto > 0:
                    repositorio.agregar_pago(registro, fecha_pago)

                resultado = self.a_diccionario(registro)
                session.commit()
                return resultado

            except IntegrityError as error:
                session.rollback()
                raise ValueError(
                    "No se pudo registrar la salida y su pago."
                ) from error

            except Exception:
                session.rollback()
                raise

    def presentes(self) -> list[dict]:
        with self.fabrica_sesiones() as session:
            repositorio = RepositorioEstadias(session)
            return [
                self.a_diccionario(estadia)
                for estadia in repositorio.listar(solo_activas=True)
            ]

    def historial(
        self,
        patente="",
        desde=None,
        hasta=None,
        modalidad="",
    ) -> list[dict]:
        for fecha in (desde, hasta):
            if fecha is not None:
                Suscripcion.validar_fecha(fecha)

        if desde is not None and hasta is not None and desde >= hasta:
            raise ValueError("El inicio del período debe ser anterior al fin.")

        if modalidad and modalidad not in MODALIDADES:
            raise ValueError("La modalidad no es válida.")

        busqueda = patente.strip().upper().replace("-", "").replace(" ", "")

        with self.fabrica_sesiones() as session:
            repositorio = RepositorioEstadias(session)
            registros = [
                self.a_diccionario(estadia)
                for estadia in repositorio.listar()
            ]

        return [
            registro
            for registro in registros
            if (not busqueda or busqueda in registro["patente"])
            and (not modalidad or registro["modalidad"] == modalidad)
            and (desde is None or registro["ingreso"] >= desde)
            and (hasta is None or registro["ingreso"] < hasta)
        ]