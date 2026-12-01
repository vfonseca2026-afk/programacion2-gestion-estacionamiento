import unittest
from datetime import datetime, timedelta

from sqlalchemy import create_engine, event, func, select
from sqlalchemy.orm import sessionmaker

from persistencia.base_datos import Base
from persistencia.modelos import EstadiaModel, PagoModel
from servicios.estacionamiento import ServicioEstacionamiento
from servicios.suscripciones import ServicioSuscripciones
from servicios.vehiculos import ServicioVehiculos


class PruebasEstacionamiento(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")

        @event.listens_for(self.engine, "connect")
        def activar_fk(conexion, registro):
            conexion.execute("PRAGMA foreign_keys=ON")

        Base.metadata.create_all(self.engine)
        self.fabrica = sessionmaker(
            bind=self.engine, expire_on_commit=False
        )

        vehiculos = ServicioVehiculos(self.fabrica)
        self.vehiculo = vehiculos.registrar("ABCD12", "Ana", "123456")
        self.servicio = ServicioEstacionamiento(self.fabrica)
        self.suscripciones = ServicioSuscripciones(self.fabrica)
        self.inicio = datetime(2026, 11, 1, 10)

    def tearDown(self):
        self.engine.dispose()

    def ingresar(self, modalidad="minuto", fecha=None):
        return self.servicio.registrar_ingreso(
            self.vehiculo["id"],
            modalidad,
            self.inicio if fecha is None else fecha,
        )

    def contar_pagos(self):
        with self.fabrica() as session:
            return session.scalar(select(func.count()).select_from(PagoModel))

    def test_ingreso_salida_y_pago(self):
        ingreso = self.ingresar()
        salida = self.servicio.registrar_salida(
            ingreso["id"], self.inicio + timedelta(seconds=70)
        )

        self.assertEqual(salida["monto"], 60)
        self.assertEqual(self.contar_pagos(), 1)
        self.assertEqual(self.servicio.presentes(), [])

    def test_rechaza_doble_ingreso(self):
        self.ingresar()

        with self.assertRaises(ValueError):
            self.ingresar()

        self.assertEqual(len(self.servicio.presentes()), 1)

    def test_cobertura_se_conserva_aunque_venza(self):
        self.suscripciones.contratar(
            self.vehiculo["id"], self.inicio, 50000
        )
        ingreso = self.ingresar(
            fecha=self.inicio + timedelta(days=29)
        )
        salida = self.servicio.registrar_salida(
            ingreso["id"], self.inicio + timedelta(days=31)
        )

        self.assertEqual(ingreso["modalidad"], "mensual")
        self.assertEqual(salida["monto"], 0)
        self.assertEqual(self.contar_pagos(), 1)

    def test_vencimiento_exacto_no_cubre_nuevo_ingreso(self):
        self.suscripciones.contratar(
            self.vehiculo["id"], self.inicio, 50000
        )
        ingreso = self.ingresar(
            fecha=self.inicio + timedelta(days=30)
        )
        self.assertEqual(ingreso["modalidad"], "minuto")

    def test_no_finaliza_dos_veces(self):
        ingreso = self.ingresar()
        fecha = self.inicio + timedelta(minutes=1)
        self.servicio.registrar_salida(ingreso["id"], fecha)

        with self.assertRaises(ValueError):
            self.servicio.registrar_salida(ingreso["id"], fecha)

        self.assertEqual(self.contar_pagos(), 1)

    def test_fallo_del_pago_revierte_salida(self):
        ingreso = self.ingresar()

        def fallar(mapper, conexion, objeto):
            raise RuntimeError("Fallo simulado del pago.")

        event.listen(PagoModel, "before_insert", fallar)

        try:
            with self.assertRaises(RuntimeError):
                self.servicio.registrar_salida(
                    ingreso["id"], self.inicio + timedelta(minutes=1)
                )
        finally:
            event.remove(PagoModel, "before_insert", fallar)

        with self.fabrica() as session:
            registro = session.get(EstadiaModel, ingreso["id"])
            self.assertIsNone(registro.salida)
            self.assertIsNone(registro.monto)

        self.assertEqual(self.contar_pagos(), 0)


if __name__ == "__main__":
    unittest.main()