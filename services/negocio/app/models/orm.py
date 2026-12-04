"""Mapeo ORM del esquema `negocio` (ver docs/modelo_datos/esquema_v1.sql).
margen_pct es columna generada en la BD: no se mapea aquí (se calcula igual en entidades.Producto)."""
import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, Enum, ForeignKey, Integer, Numeric, SmallInteger, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

ESQUEMA = "negocio"


class Base(DeclarativeBase):
    pass


antiguedad_enum = Enum("menos_1_anio", "1_a_3_anios", "mas_3_anios", name="antiguedad", schema=ESQUEMA, create_type=False)
objetivo_enum = Enum("primeras_ventas", "clientes_frecuentes", "subir_precio", name="objetivo", schema=ESQUEMA, create_type=False)


class NegocioORM(Base):
    __tablename__ = "negocios"
    __table_args__ = {"schema": ESQUEMA}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    usuario_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True))
    nombre: Mapped[str | None] = mapped_column(String(120))
    rubro: Mapped[str] = mapped_column(String(40), default="reposteria")
    distrito: Mapped[str | None] = mapped_column(String(80))
    antiguedad: Mapped[str | None] = mapped_column(antiguedad_enum)
    onboarding_paso: Mapped[int] = mapped_column(SmallInteger, default=0)
    onboarding_completado_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class CanalVentaORM(Base):
    __tablename__ = "canales_venta"
    __table_args__ = {"schema": ESQUEMA}
    id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    codigo: Mapped[str] = mapped_column(String(30))
    nombre: Mapped[str] = mapped_column(String(60))


class NegocioCanalORM(Base):
    __tablename__ = "negocio_canales"
    __table_args__ = {"schema": ESQUEMA}
    negocio_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.negocios.id"), primary_key=True)
    canal_id: Mapped[int] = mapped_column(SmallInteger, ForeignKey(f"{ESQUEMA}.canales_venta.id"), primary_key=True)


class ProductoORM(Base):
    __tablename__ = "productos"
    __table_args__ = {"schema": ESQUEMA}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    negocio_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.negocios.id"))
    nombre: Mapped[str] = mapped_column(String(120))
    costo: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    precio: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    foto_url: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class FinanzasORM(Base):
    __tablename__ = "finanzas"
    __table_args__ = {"schema": ESQUEMA}
    negocio_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.negocios.id"), primary_key=True)
    capital: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    presupuesto_mensual: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    objetivo: Mapped[str] = mapped_column(objetivo_enum)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class ZonaORM(Base):
    __tablename__ = "zonas"
    __table_args__ = {"schema": ESQUEMA}
    negocio_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.negocios.id"), primary_key=True)
    lat: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))
    lng: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))
    radio_km: Mapped[Decimal] = mapped_column(Numeric(4, 1))
    distrito_respaldo: Mapped[str | None] = mapped_column(String(80))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


# ====================================================================== Iteración 4A · seguimiento (HU-019)
class MetaPlanORM(Base):
    __tablename__ = "metas_plan"
    __table_args__ = {"schema": ESQUEMA}
    plan_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    negocio_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.negocios.id"))
    pedidos_meta: Mapped[int] = mapped_column(Integer)
    inicio: Mapped[date] = mapped_column(Date)
    fin: Mapped[date] = mapped_column(Date)
    inversion_total: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    estrategia_principal: Mapped[str | None] = mapped_column(String(160))
    aprobado_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class MetaSemanaORM(Base):
    __tablename__ = "metas_semana"
    __table_args__ = {"schema": ESQUEMA}
    plan_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.metas_plan.plan_id"), primary_key=True)
    semana: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    inversion: Mapped[Decimal] = mapped_column(Numeric(12, 2))


class VentaORM(Base):
    __tablename__ = "ventas"
    __table_args__ = {"schema": ESQUEMA}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    negocio_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.negocios.id"))
    producto_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.productos.id"))
    plan_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    monto: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    fecha: Mapped[date] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class EventoProcesadoORM(Base):
    __tablename__ = "eventos_procesados"
    __table_args__ = {"schema": ESQUEMA}
    event_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    procesado_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
