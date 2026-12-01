from tkinter import messagebox, ttk

from interfaz.comunes import cargar_tabla, crear_tabla, ejecutar
from servicios.vehiculos import ServicioVehiculos


class VistaVehiculos(ttk.Frame):
    def __init__(self, parent, al_cambiar):
        super().__init__(parent)
        self.al_cambiar = al_cambiar
        self.servicio = ServicioVehiculos()
        self.campos = {}

        formulario = ttk.LabelFrame(self, text="Registrar vehículo")
        formulario.pack(fill="x", padx=10, pady=10)

        for fila, (nombre, titulo) in enumerate((
            ("patente", "Patente"),
            ("responsable", "Nombre del responsable"),
            ("contacto", "Teléfono o correo de contacto"),
        )):
            ttk.Label(formulario, text=titulo).grid(
                row=fila, column=0, sticky="w", padx=8, pady=5
            )
            entrada = ttk.Entry(formulario, width=45)
            entrada.grid(row=fila, column=1, padx=8, pady=5)
            self.campos[nombre] = entrada

        ttk.Button(
            formulario,
            text="Registrar vehículo",
            command=lambda: ejecutar(self.registrar),
        ).grid(row=3, column=1, sticky="e", padx=8, pady=8)

        self.tabla = crear_tabla(self, [
            ("id", "ID"),
            ("patente", "Patente"),
            ("responsable", "Responsable"),
            ("contacto", "Contacto"),
        ])

    def registrar(self):
        datos = {
            nombre: entrada.get()
            for nombre, entrada in self.campos.items()
        }
        vehiculo = self.servicio.registrar(**datos)

        for entrada in self.campos.values():
            entrada.delete(0, "end")

        self.al_cambiar()
        messagebox.showinfo(
            "Vehículo registrado",
            f"Se registró la patente {vehiculo['patente']}.",
        )

    def actualizar(self):
        cargar_tabla(self.tabla, self.servicio.listar())