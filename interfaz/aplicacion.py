import tkinter as tk
from tkinter import ttk

from interfaz.comunes import ejecutar
from interfaz.consultas import VistaConsultas
from interfaz.estadias import VistaEstadias
from interfaz.suscripciones import VistaSuscripciones
from interfaz.vehiculos import VistaVehiculos


class Aplicacion(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gestión de estacionamiento")
        self.geometry("1180x760")
        self.minsize(1000, 650)

        ttk.Label(
            self,
            text="Sistema de gestión y cobro de estacionamiento",
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w", padx=15, pady=12)

        self.paneles = ttk.Notebook(self)
        self.paneles.pack(fill="both", expand=True, padx=10, pady=5)
        self.vistas = []

        for clase, titulo in (
            (VistaVehiculos, "Vehículos"),
            (VistaEstadias, "Ingresos y salidas"),
            (VistaSuscripciones, "Suscripciones"),
            (VistaConsultas, "Historiales y recaudación"),
        ):
            vista = clase(self.paneles, self.actualizar_operaciones)
            self.vistas.append(vista)
            self.paneles.add(vista, text=titulo)

        ttk.Label(
            self,
            text=(
                "Importes en pesos chilenos. "
                "El sistema registra pagos; no procesa pagos bancarios."
            ),
        ).pack(anchor="w", padx=15, pady=8)

        self.paneles.bind(
            "<<NotebookTabChanged>>",
            self.al_cambiar_pestana,
        )
        self.after_idle(self.actualizar_operaciones)

    def actualizar_operaciones(self):
        # Las consultas conservan sus filtros y se refrescan al abrir su pestaña.
        for vista in self.vistas[:3]:
            ejecutar(vista.actualizar)

    def al_cambiar_pestana(self, evento):
        seleccion = self.paneles.select()
        if seleccion:
            vista = self.paneles.nametowidget(seleccion)
            ejecutar(vista.actualizar)