from datetime import datetime
from tkinter import messagebox, ttk

from interfaz.comunes import ejecutar, leer_fecha
from servicios.suscripciones import ServicioSuscripciones
from servicios.vehiculos import ServicioVehiculos


class VistaSuscripciones(ttk.Frame):
    def __init__(self, parent, al_cambiar):
        super().__init__(parent)
        self.al_cambiar = al_cambiar
        self.servicio = ServicioSuscripciones()
        self.vehiculos = ServicioVehiculos()

        formulario = ttk.LabelFrame(
            self, text="Contratar suscripción de 30 días"
        )
        formulario.pack(fill="x", padx=15, pady=15)

        ttk.Label(formulario, text="Vehículo").grid(
            row=0, column=0, padx=8, pady=8, sticky="w"
        )
        self.vehiculo = ttk.Combobox(
            formulario, state="readonly", width=35
        )
        self.vehiculo.grid(row=0, column=1, padx=8, pady=8)

        ttk.Label(
            formulario, text="Inicio (vacío = ahora)"
        ).grid(row=1, column=0, padx=8, pady=8, sticky="w")
        self.inicio = ttk.Entry(formulario, width=38)
        self.inicio.grid(row=1, column=1, padx=8, pady=8)

        ttk.Label(
            formulario,
            text=(
                "Precio: $50.000 CLP por 30 días consecutivos.\n"
                "Formato de fecha: AAAA-MM-DD HH:MM:SS.\n"
                "Al contratar se registra el pago completo.\n"
                "No se permiten períodos superpuestos para el mismo vehículo."
            ),
        ).grid(row=2, column=0, columnspan=2, padx=8, pady=12, sticky="w")

        ttk.Button(
            formulario,
            text="Contratar y registrar pago",
            command=lambda: ejecutar(self.contratar),
        ).grid(row=3, column=1, padx=8, pady=10, sticky="e")

        self.resultado = ttk.Label(self, text="", wraplength=850)
        self.resultado.pack(anchor="w", padx=20, pady=15)

    def contratar(self):
        seleccion = self.vehiculo.get()
        if not seleccion:
            raise ValueError("Seleccione un vehículo registrado.")

        inicio = leer_fecha(self.inicio.get())
        inicio = datetime.now() if inicio is None else inicio

        if not messagebox.askyesno(
            "Confirmar contratación",
            "¿Desea contratar 30 días y registrar un pago de $50.000?",
        ):
            return

        registro = self.servicio.contratar(
            int(seleccion.split(" - ", 1)[0]),
            inicio,
            50000,
        )

        self.resultado.configure(
            text=(
                f"Suscripción #{registro['id']} registrada.\n"
                f"Inicio: {registro['inicio']:%Y-%m-%d %H:%M:%S}\n"
                f"Término exclusivo: {registro['fin']:%Y-%m-%d %H:%M:%S}\n"
                "Pago registrado: $50.000 CLP."
            )
        )
        self.inicio.delete(0, "end")
        self.al_cambiar()
        messagebox.showinfo("Contratación completada", "Suscripción y pago guardados.")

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