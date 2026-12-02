
# filtrar_pagos(): Selecciona pagos por patente, modalidad y fecha. Usa filter() con una
# lambda para decidir qué pagos cumplen las condiciones, y map() para devolver una copia de cada
# registro seleccionado.

# resumir_recaudacion(): Devuelve el total recaudado, la cantidad de pagos y los subtotales por modalidad.
# Usa filter() para separar las modalidades y reduce() para sumer los importes.

from datetime import datetime
from functools import reduce


MODALIDADES = ("minuto", "diaria", "mensual")


def filtrar_pagos(
    pagos,
    patente="",
    desde=None,
    hasta=None,
    modalidad="",
):
    """Función pura: filtra y copia registros recibidos como argumentos."""
    for fecha in (desde, hasta):
        if fecha is not None:
            if not isinstance(fecha, datetime) or fecha.tzinfo is not None:
                raise ValueError("Utilice fechas locales válidas.")

    if desde is not None and hasta is not None and desde >= hasta:
        raise ValueError("El inicio del período debe ser anterior al fin.")

    if modalidad and modalidad not in MODALIDADES:
        raise ValueError("La modalidad no es válida.")

    busqueda = patente.strip().upper().replace("-", "").replace(" ", "")

    seleccionados = filter(
        lambda pago: (
            (not busqueda or busqueda in pago["patente"])
            and (not modalidad or pago["modalidad"] == modalidad)
            and (desde is None or pago["fecha"] >= desde)
            and (hasta is None or pago["fecha"] < hasta)
        ),
        pagos,
    )

    return list(map(lambda pago: dict(pago), seleccionados))


def resumir_recaudacion(pagos):
    """Función pura: suma pagos sin consultar la base ni modificar entradas."""
    registros = list(pagos)

    por_modalidad = {
        modalidad: reduce(
            lambda acumulado, pago: acumulado + pago["monto"],
            filter(
                lambda pago: pago["modalidad"] == modalidad,
                registros,
            ),
            0,
        )
        for modalidad in MODALIDADES
    }

    return {
        "total": reduce(
            lambda acumulado, pago: acumulado + pago["monto"],
            registros,
            0,
        ),
        "cantidad_pagos": len(registros),
        "por_modalidad": por_modalidad,
    }