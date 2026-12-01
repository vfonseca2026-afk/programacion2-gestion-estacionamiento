import unittest
from copy import deepcopy
from datetime import datetime, timedelta

from procesamiento.reportes import filtrar_pagos, resumir_recaudacion


class PruebasReportes(unittest.TestCase):
    def setUp(self):
        self.fecha = datetime(2026, 11, 30, 10)
        self.pagos = [
            {
                "id": 1,
                "fecha": self.fecha,
                "patente": "ABCD12",
                "modalidad": "mensual",
                "monto": 50000,
            },
            {
                "id": 2,
                "fecha": self.fecha + timedelta(hours=1),
                "patente": "EFGH34",
                "modalidad": "minuto",
                "monto": 60,
            },
            {
                "id": 3,
                "fecha": self.fecha + timedelta(hours=2),
                "patente": "ABCD12",
                "modalidad": "diaria",
                "monto": 10000,
            },
        ]

    def test_totales_por_modalidad(self):
        resumen = resumir_recaudacion(self.pagos)

        self.assertEqual(resumen["total"], 60060)
        self.assertEqual(resumen["cantidad_pagos"], 3)
        self.assertEqual(
            resumen["por_modalidad"],
            {"minuto": 60, "diaria": 10000, "mensual": 50000},
        )

    def test_filtros_combinados(self):
        resultado = filtrar_pagos(
            self.pagos,
            patente="ab-cd",
            modalidad="diaria",
        )
        self.assertEqual([pago["id"] for pago in resultado], [3])

    def test_periodo_incluye_inicio_excluye_fin(self):
        resultado = filtrar_pagos(
            self.pagos,
            desde=self.fecha,
            hasta=self.fecha + timedelta(hours=1),
        )
        self.assertEqual([pago["id"] for pago in resultado], [1])

    def test_coleccion_vacia(self):
        resumen = resumir_recaudacion([])
        self.assertEqual(resumen["total"], 0)
        self.assertEqual(resumen["cantidad_pagos"], 0)

    def test_no_modifica_entradas(self):
        originales = deepcopy(self.pagos)
        resultado = filtrar_pagos(self.pagos)
        resumir_recaudacion(self.pagos)

        self.assertEqual(self.pagos, originales)

        resultado[0]["monto"] = 1
        self.assertEqual(self.pagos, originales)

    def test_rechaza_periodo_invertido(self):
        with self.assertRaises(ValueError):
            filtrar_pagos(
                self.pagos,
                desde=self.fecha + timedelta(days=1),
                hasta=self.fecha,
            )


if __name__ == "__main__":
    unittest.main()