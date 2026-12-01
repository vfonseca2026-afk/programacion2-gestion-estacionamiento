import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

from sqlalchemy import create_engine, event, func, select
from sqlalchemy.orm import sessionmaker

from persistencia.base_datos import Base
from persistencia.modelos import PagoModel, SuscripcionModel, VehiculoModel
from servicios.suscripciones import ServicioSuscripciones


class PruebasServicioSuscripciones(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")

        @event.listens_for(self.engine, "connect")
        def activar_fk(conexion, registro):
            conexion.execute("PRAGMA foreign_keys=ON")

        Base.metadata.create_all(self.engine)
        self.fabrica = sessionmaker(
            bind=self.engine,
            expire_on_commit=False,
        )
        self.servicio = ServicioSuscripciones(self.fabrica)
        self.inicio = datetime(2026, 11, 30, 10)

        with self.fabrica() as session:
            vehiculo = VehiculoModel(
                patente="ABCD12",
                responsable="Ana",
                contacto="123456",
            )
            session.add(vehiculo)
            session.commit()
            self.vehiculo_id = vehiculo.id

    def tearDown(self):
        self.engine.dispose()

    def contar(self, modelo):
        with self.fabrica() as session:
            return session.scalar(
                select(func.count()).select_from(modelo)
            )

    def contratar(self, inicio=None):
        return self.servicio.contratar(
            self.vehiculo_id,
            self.inicio if inicio is None else inicio,
            50000,
            fecha_pago=self.inicio,
        )

    def test_guarda_suscripcion_y_pago(self):
        creada = self.contratar()

        self.assertEqual(self.contar(SuscripcionModel), 1)
        self.assertEqual(self.contar(PagoModel), 1)

        with self.fabrica() as session:
            pago = session.scalar(select(PagoModel))
            self.assertEqual(pago.suscripcion_id, creada["id"])
            self.assertEqual(pago.monto, 50000)
            self.assertEqual(pago.fecha, self.inicio)

    def test_rechaza_superposicion_sin_crear_otro_pago(self):
        self.contratar()

        with self.assertRaises(ValueError):
            self.contratar(self.inicio + timedelta(days=1))

        self.assertEqual(self.contar(SuscripcionModel), 1)
        self.assertEqual(self.contar(PagoModel), 1)

    def test_permite_renovacion_consecutiva(self):
        self.contratar()
        self.contratar(self.inicio + timedelta(days=30))

        self.assertEqual(self.contar(SuscripcionModel), 2)
        self.assertEqual(self.contar(PagoModel), 2)

    def test_rechaza_vehiculo_inexistente(self):
        with self.assertRaises(ValueError):
            self.servicio.contratar(9999, self.inicio, 50000)

        self.assertEqual(self.contar(SuscripcionModel), 0)
        self.assertEqual(self.contar(PagoModel), 0)

    def test_fallo_del_pago_revierte_la_suscripcion(self):
        def fallar_pago(mapper, conexion, objeto):
            raise RuntimeError("Fallo simulado al guardar el pago.")

        event.listen(PagoModel, "before_insert", fallar_pago)

        try:
            with self.assertRaises(RuntimeError):
                self.contratar()
        finally:
            event.remove(PagoModel, "before_insert", fallar_pago)

        self.assertEqual(self.contar(SuscripcionModel), 0)
        self.assertEqual(self.contar(PagoModel), 0)

        # Después del rollback se puede completar una nueva operación.
        self.contratar()
        self.assertEqual(self.contar(PagoModel), 1)


if __name__ == "__main__":
    unittest.main()