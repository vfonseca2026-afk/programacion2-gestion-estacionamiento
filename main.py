import tkinter as tk
from tkinter import messagebox

from sqlalchemy.exc import SQLAlchemyError

from interfaz.aplicacion import Aplicacion
from persistencia.base_datos import inicializar_base


def main():
    try:
        inicializar_base()
    except SQLAlchemyError:
        ventana = tk.Tk()
        ventana.withdraw()
        messagebox.showerror(
            "No se pudo iniciar",
            "No fue posible abrir o preparar la base de datos.",
        )
        ventana.destroy()
        return

    aplicacion = Aplicacion()
    aplicacion.mainloop()


if __name__ == "__main__":
    main()