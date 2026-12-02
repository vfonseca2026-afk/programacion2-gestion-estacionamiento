
# Define la ubicación de estacionamiento.db, configura el motor de SQLALchemy
# y habilita las claves foráneas de SQLite. SessionLocal crea las sesiones que usan los servicios.
# Al arrancar, inicializar_base() crea las tablas que faltan.

from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker


RUTA_BASE = Path(__file__).resolve().parent.parent / "estacionamiento.db"


class Base(DeclarativeBase):
    pass


engine = create_engine(f"sqlite:///{RUTA_BASE.as_posix()}")


@event.listens_for(engine, "connect")
def activar_claves_foraneas(conexion, registro):
    cursor = conexion.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def inicializar_base() -> None:
    from persistencia import modelos

    Base.metadata.create_all(engine)