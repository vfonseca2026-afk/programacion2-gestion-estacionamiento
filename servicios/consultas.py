
# historial_pagos(): obtiene los pagos del repositorio y se los pasa a filtrar_pagos().
# recaudacion() reutiliza ese gistorial con el período solicitado u llama a resumir_recaudación().

from persistencia.base_datos import SessionLocal
from persistencia.repositorio_pagos import RepositorioPagos
from procesamiento.reportes import filtrar_pagos, resumir_recaudacion


class ServicioConsultas:
    def __init__(self, fabrica_sesiones=SessionLocal):
        self.fabrica_sesiones = fabrica_sesiones

    def historial_pagos(
        self,
        patente="",
        desde=None,
        hasta=None,
        modalidad="",
    ) -> list[dict]:
        with self.fabrica_sesiones() as session:
            pagos = RepositorioPagos(session).listar()

        return filtrar_pagos(
            pagos,
            patente=patente,
            desde=desde,
            hasta=hasta,
            modalidad=modalidad,
        )

    def recaudacion(self, desde=None, hasta=None) -> dict:
        pagos = self.historial_pagos(desde=desde, hasta=hasta)
        return resumir_recaudacion(pagos)