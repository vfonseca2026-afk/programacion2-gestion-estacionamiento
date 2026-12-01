from tkinter import messagebox, ttk

from interfaz.comunes import (
    cargar_tabla,
    crear_tabla,
    ejecutar,
    leer_fecha,
)
from servicios.estacionamiento import ServicioEstacionamiento
from servicios.vehiculos import ServicioVehiculos


class VistaEstadias(ttk.Frame):
    def __init__(self, parent, al_cambiar):
        super().__init__(parent)
        self.al_cambiar = al_cambiar
        self.servicio = ServicioEstacionamiento()
        self.vehiculos = ServicioVehiculos()

        ingreso = ttk.LabelFrame(self, text="Registrar ingreso")
        ingreso.pack(fill="x", padx=10, pady=10)

        ttk.Label(ingreso, text="Vehículo").grid(
            row=0, column=0, padx=5, pady=5
        )
        self.vehiculo = ttk.Combobox(
            ingreso, state="readonly", width=28
        )
        self.vehiculo.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(ingreso, text="Modalidad").grid(row=0, column=2)
        self.modalidad = ttk.Combobox(
            ingreso,
            state="readonly",
            values=("minuto", "diaria"),
            width=12,
        )
        self.modalidad.set("minuto")
        self.modalidad.grid(row=0, column=3, padx=5)

        ttk.Label(
            ingreso,
            text="Fecha de ingreso (vacía = ahora)",
        ).grid(row=1, column=0, padx=5, pady=5)
        self.fecha_ingreso = ttk.Entry(ingreso, width=28)
        self.fecha_ingreso.grid(row=1, column=1, padx=5)

        ttk.Button(
            ingreso,
            text="Registrar ingreso",
            command=lambda: ejecutar(self.registrar_ingreso),
        ).grid(row=1, column=3, padx=5, pady=5)

        ttk.Label(
            ingreso,
            text=(
                "$30/minuto · $10.000 por bloque de 24 horas. "
                "La cobertura mensual se aplica automáticamente.\n"
                "Fechas: AAAA-MM-DD HH:MM:SS."
            ),
        ).grid(row=2, column=0, columnspan=4, sticky="w", padx=5, pady=5)

        salida = ttk.LabelFrame(
            self, text="Seleccionar un vehículo presente y registrar salida"
        )
        salida.pack(fill="x", padx=10, pady=5)

        ttk.Label(
            salida, text="Fecha de salida (vacía = ahora)"
        ).pack(side="left", padx=5, pady=8)
        self.fecha_salida = ttk.Entry(salida, width=25)
        self.fecha_salida.pack(side="left", padx=5)

        ttk.Button(
            salida,
            text="Finalizar estadía y registrar pago",
            command=lambda: ejecutar(self.registrar_salida),
        ).pack(side="left", padx=5)

        self.tabla = crear_tabla(self, [
            ("id", "Estadía"),
            ("patente", "Patente"),
            ("ingreso", "Ingreso"),
            ("modalidad", "Modalidad"),
            ("tarifa", "Tarifa CLP"),
        ])

    def registrar_ingreso(self):
        seleccion = self.vehiculo.get()
        if not seleccion:
            raise ValueError("Seleccione un vehículo registrado.")

        vehiculo_id = int(seleccion.split(" - ", 1)[0])
        registro = self.servicio.registrar_ingreso(
            vehiculo_id,
            self.modalidad.get(),
            leer_fecha(self.fecha_ingreso.get()),
        )

        self.fecha_ingreso.delete(0, "end")
        self.al_cambiar()
        messagebox.showinfo(
            "Ingreso registrado",
            f"Patente: {registro['patente']}\n"
            f"Modalidad aplicada: {registro['modalidad']}",
        )

    def registrar_salida(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            raise ValueError("Seleccione una estadía de la tabla.")

        if not messagebox.askyesno(
            "Confirmar salida",
            "¿Desea finalizar esta estadía y registrar su pago, "
            "si corresponde?",
        ):
            return

        registro = self.servicio.registrar_salida(
            int(seleccion[0]),
            leer_fecha(self.fecha_salida.get()),
        )

        self.fecha_salida.delete(0, "end")
        self.al_cambiar()
        messagebox.showinfo(
            "Salida registrada",
            f"Patente: {registro['patente']}\n"
            f"Importe: ${registro['monto']:,} CLP\n"
            + (
                "Estadía cubierta: no se generó otro pago."
                if registro["modalidad"] == "mensual"
                else "Pago registrado."
            ),
        )

    def actualizar(self):
        anterior = self.vehiculo.get()
        opciones = [
            f"{vehiculo['id']} - {vehiculo['patente']}"
            for vehiculo in self.vehiculos.listar()
        ]
        self.vehiculo["values"] = opciones

        if anterior in opciones:
            self.vehiculo.set(anterior)
        else:
            self.vehiculo.set(opciones[0] if opciones else "")

        cargar_tabla(self.tabla, self.servicio.presentes())