import unittest
from datetime import datetime, timedelta

from dominio.modalidades.diaria import ModalidadDiaria
from dominio.modalidades.mensual import ModalidadMensual
from dominio.modalidades.modalidad_cobro import ModalidadCobro
from dominio.modalidades.por_minuto import ModalidadPorMinuto


class PruebasCobros(unittest.TestCase):
    def setUp(self):
        self.ingreso = datetime(2026, 11, 1, 10, 0)

    def test_redondeo_por_minuto(self):
        modalidad = ModalidadPorMinuto(30)

        casos = [
            (timedelta(0), 30),
            (timedelta(minutes=1), 30),
            (timedelta(minutes=1, seconds=10), 60),
            (timedelta(minutes=1, microseconds=1), 60),
        ]

        for duracion, esperado in casos:
            with self.subTest(duracion=duracion):
                obtenido = modalidad.calcular_importe(
                    self.ingreso, self.ingreso + duracion
                )
                self.assertEqual(obtenido, esperado)

    def test_redondeo_diario(self):
        modalidad = ModalidadDiaria(10000)

        casos = [
            (timedelta(0), 10000),
            (timedelta(hours=24), 10000),
            (timedelta(hours=24, minutes=1), 20000),
            (timedelta(hours=24, microseconds=1), 20000),
        ]

        for duracion, esperado in casos:
            with self.subTest(duracion=duracion):
                obtenido = modalidad.calcular_importe(
                    self.ingreso, self.ingreso + duracion
                )
                self.assertEqual(obtenido, esperado)

    def test_calculo_polimorfico(self):
        salida = self.ingreso + timedelta(seconds=70)

        modalidades = [
            ModalidadPorMinuto(30),
            ModalidadDiaria(10000),
            ModalidadMensual(50000),
        ]

        importes = [
            modalidad.calcular_importe(self.ingreso, salida)
            for modalidad in modalidades
        ]

        self.assertEqual(importes, [60, 10000, 0])

    def test_rechaza_salida_anterior(self):
        modalidades = [
            ModalidadPorMinuto(30),
            ModalidadDiaria(10000),
            ModalidadMensual(50000),
        ]

        for modalidad in modalidades:
            with self.subTest(modalidad=type(modalidad).__name__):
                with self.assertRaises(ValueError):
                    modalidad.calcular_importe(
                        self.ingreso,
                        self.ingreso - timedelta(seconds=1),
                    )

    def test_rechaza_tarifas_invalidas(self):
        for tarifa in [0, -1, True, 1.5, "30"]:
            with self.subTest(tarifa=tarifa):
                with self.assertRaises(ValueError):
                    ModalidadPorMinuto(tarifa)

    def test_setter_conserva_tarifa_si_el_cambio_es_invalido(self):
        modalidad = ModalidadPorMinuto(30)

        with self.assertRaises(ValueError):
            modalidad.tarifa = 0

        self.assertEqual(modalidad.tarifa, 30)

    def test_clase_base_es_abstracta(self):
        with self.assertRaises(TypeError):
            ModalidadCobro(30)


if __name__ == "__main__":
    unittest.main()