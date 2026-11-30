import unittest
from datetime import datetime, timedelta

from dominio.estadia import Estadia
from dominio.modalidades.por_minuto import ModalidadPorMinuto
from dominio.vehiculo import Vehiculo


class PruebasEntidades(unittest.TestCase):
    def test_normaliza_patente(self):
        vehiculo = Vehiculo(" ab-cd 12 ", " Ana ", " 123456 ")
        self.assertEqual(vehiculo.patente, "ABCD12")
        self.assertEqual(vehiculo.responsable, "Ana")

    def test_rechaza_patente_vacia(self):
        with self.assertRaises(ValueError):
            Vehiculo(" -- ", "Ana", "123456")

    def test_finaliza_y_rechaza_segunda_salida(self):
        ingreso = datetime(2026, 11, 30, 10)
        estadia = Estadia(1, ingreso, ModalidadPorMinuto(30))

        self.assertEqual(
            estadia.finalizar(ingreso + timedelta(seconds=70)),
            60,
        )
        self.assertFalse(estadia.activa)

        with self.assertRaises(ValueError):
            estadia.finalizar(ingreso + timedelta(minutes=5))

    def test_salida_invalida_conserva_estadia_activa(self):
        ingreso = datetime(2026, 11, 30, 10)
        estadia = Estadia(1, ingreso, ModalidadPorMinuto(30))

        with self.assertRaises(ValueError):
            estadia.finalizar(ingreso - timedelta(seconds=1))

        self.assertTrue(estadia.activa)
        self.assertIsNone(estadia.monto)


if __name__ == "__main__":
    unittest.main()