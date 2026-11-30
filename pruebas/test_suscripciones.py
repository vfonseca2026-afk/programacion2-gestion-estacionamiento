import unittest
from datetime import datetime, timedelta, timezone

from dominio.suscripcion import Suscripcion


class PruebasSuscripciones(unittest.TestCase):
    def setUp(self):
        self.inicio = datetime(2026, 1, 31, 10, 0)
        self.suscripcion = Suscripcion(1, self.inicio)

    def test_duracion_de_treinta_dias(self):
        self.assertEqual(
            self.suscripcion.fin,
            self.inicio + timedelta(days=30),
        )

    def test_limites_de_vigencia(self):
        casos = [
            (self.inicio - timedelta(microseconds=1), False),
            (self.inicio, True),
            (self.suscripcion.fin - timedelta(microseconds=1), True),
            (self.suscripcion.fin, False),
        ]

        for fecha, esperado in casos:
            with self.subTest(fecha=fecha):
                self.assertEqual(
                    self.suscripcion.esta_vigente(fecha),
                    esperado,
                )

    def test_detecta_superposicion_del_mismo_vehiculo(self):
        otra = Suscripcion(1, self.inicio + timedelta(days=15))

        self.assertTrue(self.suscripcion.se_superpone_con(otra))
        self.assertTrue(otra.se_superpone_con(self.suscripcion))

    def test_permite_periodos_consecutivos(self):
        siguiente = Suscripcion(1, self.suscripcion.fin)

        self.assertFalse(self.suscripcion.se_superpone_con(siguiente))
        self.assertFalse(siguiente.se_superpone_con(self.suscripcion))

    def test_distintos_vehiculos_no_entran_en_conflicto(self):
        otra = Suscripcion(2, self.inicio)

        self.assertFalse(self.suscripcion.se_superpone_con(otra))

    def test_rechaza_identificadores_invalidos(self):
        for identificador in [0, -1, True, 1.5, "1"]:
            with self.subTest(identificador=identificador):
                with self.assertRaises(ValueError):
                    Suscripcion(identificador, self.inicio)

    def test_rechaza_fechas_invalidas(self):
        fechas = [
            "2026-01-31",
            None,
            datetime(2026, 1, 31, tzinfo=timezone.utc),
            datetime.max,
        ]

        for fecha in fechas:
            with self.subTest(fecha=fecha):
                with self.assertRaises(ValueError):
                    Suscripcion(1, fecha)


if __name__ == "__main__":
    unittest.main()