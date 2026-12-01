from datetime import datetime
from tkinter import messagebox, ttk

from sqlalchemy.exc import SQLAlchemyError


def ejecutar(accion):
    """Evita que los errores esperables interrumpan la interacción."""
    try:
        accion()
    except ValueError as error:
        messagebox.showerror("Revise los datos", str(error))
    except SQLAlchemyError:
        messagebox.showerror(
            "Error de almacenamiento",
            "No se pudo completar la operación. "
            "Compruebe que la base de datos esté disponible.",
        )


def leer_fecha(texto):
    """Una entrada vacía representa una fecha no especificada."""
    texto = texto.strip()

    if not texto:
        return None

    for formato in (
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d",
    ):
        try:
            return datetime.strptime(texto, formato)
        except ValueError:
            continue

    raise ValueError(
        "Fecha inválida. Utilice AAAA-MM-DD HH:MM:SS "
        "o AAAA-MM-DD."
    )


def crear_tabla(parent, columnas):
    contenedor = ttk.Frame(parent)
    contenedor.pack(fill="both", expand=True, padx=10, pady=10)

    nombres = [nombre for nombre, titulo in columnas]
    tabla = ttk.Treeview(
        contenedor,
        columns=nombres,
        show="headings",
        selectmode="browse",
        height=10,
    )

    for nombre, titulo in columnas:
        tabla.heading(nombre, text=titulo)
        tabla.column(nombre, width=145, minwidth=80)

    vertical = ttk.Scrollbar(
        contenedor, orient="vertical", command=tabla.yview
    )
    horizontal = ttk.Scrollbar(
        contenedor, orient="horizontal", command=tabla.xview
    )
    tabla.configure(
        yscrollcommand=vertical.set,
        xscrollcommand=horizontal.set,
    )

    tabla.grid(row=0, column=0, sticky="nsew")
    vertical.grid(row=0, column=1, sticky="ns")
    horizontal.grid(row=1, column=0, sticky="ew")
    contenedor.rowconfigure(0, weight=1)
    contenedor.columnconfigure(0, weight=1)

    return tabla


def cargar_tabla(tabla, registros):
    elementos = tabla.get_children()
    if elementos:
        tabla.delete(*elementos)

    def mostrar(valor):
        if valor is None:
            return ""
        if isinstance(valor, datetime):
            return valor.strftime("%Y-%m-%d %H:%M:%S")
        return str(valor)

    for registro in registros:
        tabla.insert(
            "",
            "end",
            iid=str(registro["id"]),
            values=[
                mostrar(registro.get(columna))
                for columna in tabla["columns"]
            ],
        )