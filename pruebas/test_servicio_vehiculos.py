import unittest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from persistencia.base_datos import Base
from persistencia import modelos
from servicios.vehiculos import ServicioVehiculos


class PruebasServicioVehiculos(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        fabrica = sessionmaker(bind=self.engine, expire_on_commit=False)
        self.servicio = ServicioVehiculos(fabrica)

    def tearDown(self):
        self.engine.dispose()

    def test_registra_y_consulta(self):
        creado = self.servicio.registrar("ab-cd12", "Ana", "123456")
        listado = self.servicio.listar()

        self.assertEqual(creado["patente"], "ABCD12")
        self.assertEqual(listado, [creado])

    def test_rechaza_duplicado_normalizado(self):
        self.servicio.registrar("ABCD12", "Ana", "123456")

        with self.assertRaises(ValueError):
            self.servicio.registrar("ab-cd 12", "Luis", "654321")

        self.assertEqual(len(self.servicio.listar()), 1)

    def test_error_no_impide_registro_posterior(self):
        with self.assertRaises(ValueError):
            self.servicio.registrar("", "Ana", "123456")

        self.servicio.registrar("ABCD12", "Ana", "123456")
        self.assertEqual(len(self.servicio.listar()), 1)


if __name__ == "__main__":
    unittest.main()