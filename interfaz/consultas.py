from tkinter import ttk

from interfaz.comunes import (
    cargar_tabla,
    crear_tabla,
    ejecutar,
    leer_fecha,
)
from servicios.consultas import ServicioConsultas
from servicios.estacionamiento import ServicioEstacionamiento


class VistaConsultas(ttk.Frame):
    def __init__(self, parent, al_cambiar):
        super().__init__(parent)
        self.consultas = ServicioConsultas()
        self.estacionamiento = ServicioEstacionamiento()

        filtros = ttk.LabelFrame(self, text="Filtros de historiales")
        filtros.pack(fill="x", padx=10, pady=10)

        self.campos = {}

        for columna, (nombre, titulo) in enumerate((
            ("patente", "Patente"),
            ("desde", "Desde, incluido"),
            ("hasta", "Hasta, excluido"),
        )):
            ttk.Label(filtros, text=titulo).grid(
                row=0, column=columna, padx=5, pady=5
            )
            entrada = ttk.Entry(filtros, width=25)
            entrada.grid(row=1, column=columna, padx=5, pady=5)
            self.campos[nombre] = entrada

        ttk.Label(filtros, text="Modalidad").grid(row=0, column=3)
        self.modalidad = ttk.Combobox(
            filtros,
            state="readonly",
            values=("", "minuto", "diaria", "mensual"),
            width=12,
        )
        self.modalidad.grid(row=1, column=3, padx=5)

        ttk.Button(
            filtros,
            text="Aplicar",
            command=lambda: ejecutar(self.actualizar),
        ).grid(row=1, column=4, padx=5)

        ttk.Button(
            filtros,
            text="Limpiar",
            command=lambda: ejecutar(self.limpiar),
        ).grid(row=1, column=5, padx=5)

        ttk.Label(
            filtros,
            text=(
                "Fechas: AAAA-MM-DD HH:MM:SS. Vacío = sin límite.\n"
                "Estadías: se filtran por ingreso. Pagos: por fecha de registro.\n"
                "Para incluir un día completo, use como «Hasta» el día siguiente."
            ),
        ).grid(row=2, column=0, columnspan=6, sticky="w", padx=5, pady=5)

        self.resumen = ttk.Label(self, text="", wraplength=1100)
        self.resumen.pack(fill="x", padx=15, pady=5)

        paneles = ttk.Notebook(self)
        paneles.pack(fill="both", expand=True, padx=5, pady=5)

        panel_estadias = ttk.Frame(paneles)
        panel_pagos = ttk.Frame(paneles)
        paneles.add(panel_estadias, text="Historial de estadías")
        paneles.add(panel_pagos, text="Historial de pagos")

        self.tabla_estadias = crear_tabla(panel_estadias, [
            ("id", "Estadía"),
            ("patente", "Patente"),
            ("ingreso", "Ingreso"),
            ("salida", "Salida"),
            ("modalidad", "Modalidad"),
            ("monto", "Cobro CLP"),
        ])

        self.tabla_pagos = crear_tabla(panel_pagos, [
            ("id", "Pago"),
            ("patente", "Patente"),
            ("fecha", "Registro del pago"),
            ("modalidad", "Modalidad"),
            ("monto", "Importe CLP"),
        ])

    def limpiar(self):
        for entrada in self.campos.values():
            entrada.delete(0, "end")
        self.modalidad.set("")
        self.actualizar()

    def actualizar(self):
        desde = leer_fecha(self.campos["desde"].get())
        hasta = leer_fecha(self.campos["hasta"].get())

        filtros = {
            "patente": self.campos["patente"].get(),
            "desde": desde,
            "hasta": hasta,
            "modalidad": self.modalidad.get(),
        }

        estadias = self.estacionamiento.historial(**filtros)
        pagos = self.consultas.historial_pagos(**filtros)
        resumen = self.consultas.recaudacion(desde=desde, hasta=hasta)
        importes = resumen["por_modalidad"]

        cargar_tabla(self.tabla_estadias, estadias)
        cargar_tabla(self.tabla_pagos, pagos)

        self.resumen.configure(
            text=(
                "Recaudación del período — todas las patentes y modalidades:\n"
                f"Total: ${resumen['total']:,} CLP | "
                f"Minuto: ${importes['minuto']:,} | "
                f"Diaria: ${importes['diaria']:,} | "
                f"Mensual: ${importes['mensual']:,} | "
                f"Pagos: {resumen['cantidad_pagos']}"
            )
        )