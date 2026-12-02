
# Traduce las clases VehiculoModel, EstadiaModel, SuscripcionModel y PagoModel
# a tablas de SQLite. Define columnas, relaciones y restricciones, como una patente única,
# una sola estadía activa por vehículo y un pago asociado a una estadía o a una suscripción.

from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from persistencia.base_datos import Base


class VehiculoModel(Base):
    __tablename__ = "vehiculos"

    id: Mapped[int] = mapped_column(primary_key=True)
    patente: Mapped[str] = mapped_column(String(20), unique=True)
    responsable: Mapped[str] = mapped_column(String(100))
    contacto: Mapped[str] = mapped_column(String(100))

    estadias: Mapped[list["EstadiaModel"]] = relationship(
        back_populates="vehiculo"
    )
    suscripciones: Mapped[list["SuscripcionModel"]] = relationship(
        back_populates="vehiculo"
    )


class SuscripcionModel(Base):
    __tablename__ = "suscripciones"
    __table_args__ = (
        CheckConstraint("fin > inicio", name="suscripcion_periodo_valido"),
        CheckConstraint("tarifa > 0", name="suscripcion_tarifa_positiva"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    vehiculo_id: Mapped[int] = mapped_column(
        ForeignKey("vehiculos.id"), index=True
    )
    inicio: Mapped[datetime] = mapped_column(DateTime)
    fin: Mapped[datetime] = mapped_column(DateTime)
    tarifa: Mapped[int] = mapped_column(Integer)

    vehiculo: Mapped["VehiculoModel"] = relationship(
        back_populates="suscripciones"
    )
    estadias: Mapped[list["EstadiaModel"]] = relationship(
        back_populates="suscripcion"
    )
    pago: Mapped["PagoModel | None"] = relationship(
        back_populates="suscripcion", uselist=False
    )


class EstadiaModel(Base):
    __tablename__ = "estadias"
    __table_args__ = (
        CheckConstraint(
            "modalidad IN ('minuto', 'diaria', 'mensual')",
            name="estadia_modalidad_valida",
        ),
        CheckConstraint("tarifa > 0", name="estadia_tarifa_positiva"),
        CheckConstraint(
            "(salida IS NULL AND monto IS NULL) OR "
            "(salida IS NOT NULL AND salida >= ingreso "
            "AND monto IS NOT NULL AND monto >= 0)",
            name="estadia_cierre_coherente",
        ),
        CheckConstraint(
            "(modalidad = 'mensual' AND suscripcion_id IS NOT NULL) OR "
            "(modalidad IN ('minuto', 'diaria') AND suscripcion_id IS NULL)",
            name="estadia_cobertura_coherente",
        ),
        CheckConstraint(
            "modalidad != 'mensual' OR monto IS NULL OR monto = 0",
            name="estadia_mensual_sin_cobro_adicional",
        ),
        Index(
            "una_estadia_activa_por_vehiculo",
            "vehiculo_id",
            unique=True,
            sqlite_where=text("salida IS NULL"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    vehiculo_id: Mapped[int] = mapped_column(
        ForeignKey("vehiculos.id"), index=True
    )
    ingreso: Mapped[datetime] = mapped_column(DateTime)
    salida: Mapped[datetime | None] = mapped_column(DateTime)
    modalidad: Mapped[str] = mapped_column(String(10))
    tarifa: Mapped[int] = mapped_column(Integer)
    monto: Mapped[int | None] = mapped_column(Integer)
    suscripcion_id: Mapped[int | None] = mapped_column(
        ForeignKey("suscripciones.id")
    )

    vehiculo: Mapped["VehiculoModel"] = relationship(
        back_populates="estadias"
    )
    suscripcion: Mapped["SuscripcionModel | None"] = relationship(
        back_populates="estadias"
    )
    pago: Mapped["PagoModel | None"] = relationship(
        back_populates="estadia", uselist=False
    )


class PagoModel(Base):
    __tablename__ = "pagos"
    __table_args__ = (
        CheckConstraint("monto > 0", name="pago_monto_positivo"),
        CheckConstraint(
            "(modalidad IN ('minuto', 'diaria') "
            "AND estadia_id IS NOT NULL AND suscripcion_id IS NULL) OR "
            "(modalidad = 'mensual' "
            "AND suscripcion_id IS NOT NULL AND estadia_id IS NULL)",
            name="pago_origen_coherente",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    fecha: Mapped[datetime] = mapped_column(DateTime, index=True)
    monto: Mapped[int] = mapped_column(Integer)
    modalidad: Mapped[str] = mapped_column(String(10))

    estadia_id: Mapped[int | None] = mapped_column(
        ForeignKey("estadias.id"), unique=True
    )
    suscripcion_id: Mapped[int | None] = mapped_column(
        ForeignKey("suscripciones.id"), unique=True
    )

    estadia: Mapped["EstadiaModel | None"] = relationship(
        back_populates="pago"
    )
    suscripcion: Mapped["SuscripcionModel | None"] = relationship(
        back_populates="pago"
    )