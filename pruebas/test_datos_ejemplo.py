import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from sqlalchemy import create_engine, event, func, select
from sqlalchemy.orm import sessionmaker

from datos_ejemplo import cargar_ejemplos
from persistencia.base_datos import Base
from persistencia.modelos import EstadiaModel, PagoModel, SuscripcionModel, VehiculoModel
from servicios.consultas import ServicioConsultas


class PruebasDatosEjemplo(unittest.TestCase):
    def setUp(self):
        self.temporal = tempfile.TemporaryDirectory()
        ruta = Path(self.temporal.name) / "pruebas.db"
        self.url = f"sqlite:///{ruta.as_posix()}"
        self.engine = create_engine(self.url)

        @event.listens_for(self.engine, "connect")
        def activar_fk(conexion, registro):
            conexion.execute("PRAGMA foreign_keys=ON")

        Base.metadata.create_all(self.engine)
        self.fabrica = sessionmaker(bind=self.engine, expire_on_commit=False)
        self.fecha = datetime(2026, 11, 30, 20)

    def tearDown(self):
        self.engine.dispose()
        self.temporal.cleanup()

    def cantidades(self):
        with self.fabrica() as session:
            return [session.scalar(select(func.count()).select_from(modelo))
                    for modelo in (VehiculoModel, SuscripcionModel, EstadiaModel, PagoModel)]

    def test_carga_y_recaudacion(self):
        cargar_ejemplos(self.fabrica, self.fecha)
        self.assertEqual(self.cantidades(), [4, 2, 4, 4])
        resumen = ServicioConsultas(self.fabrica).recaudacion()
        self.assertEqual(resumen["total"], 120060)
        self.assertEqual(resumen["por_modalidad"],
                         {"minuto": 60, "diaria": 20000, "mensual": 100000})

    def test_repeticion_no_duplica(self):
        cargar_ejemplos(self.fabrica, self.fecha)
        with self.assertRaises(ValueError):
            cargar_ejemplos(self.fabrica, self.fecha)
        self.assertEqual(self.cantidades(), [4, 2, 4, 4])

    def test_persistencia_al_reabrir_archivo(self):
        cargar_ejemplos(self.fabrica, self.fecha)
        self.engine.dispose()
        nuevo_engine = create_engine(self.url)
        try:
            fabrica = sessionmaker(bind=nuevo_engine)
            resumen = ServicioConsultas(fabrica).recaudacion()
            self.assertEqual(resumen["total"], 120060)
            self.assertEqual(resumen["cantidad_pagos"], 4)
        finally:
            nuevo_engine.dispose()

    def test_fallo_revierte_toda_la_carga(self):
        def fallar(mapper, conexion, objeto):
            raise RuntimeError("Fallo simulado del pago")

        event.listen(PagoModel, "before_insert", fallar)
        try:
            with self.assertRaises(RuntimeError):
                cargar_ejemplos(self.fabrica, self.fecha)
        finally:
            event.remove(PagoModel, "before_insert", fallar)
        self.assertEqual(self.cantidades(), [0, 0, 0, 0])


if __name__ == "__main__":
    unittest.main()
