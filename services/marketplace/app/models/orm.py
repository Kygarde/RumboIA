"""Mapeo ORM del esquema `marketplace` (migración 0001)."""
import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import BigInteger, Boolean, Date, DateTime, Enum, ForeignKey, Numeric, SmallInteger, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

E = "marketplace"


class Base(DeclarativeBase):
    pass


est_sol = Enum("pendiente", "respondida", "aceptada", "rechazada", "cerrada", "cancelada", name="estado_solicitud", schema=E, create_type=False)
est_com = Enum("pendiente", "cobrada", "anulada", name="estado_comision", schema=E, create_type=False)
est_anu = Enum("borrador", "en_revision", "activo", "rechazado", "finalizado", name="estado_anuncio", schema=E, create_type=False)
tipo_int = Enum("impresion", "clic", name="tipo_interaccion", schema=E, create_type=False)


class CategoriaORM(Base):
    __tablename__ = "categorias"
    __table_args__ = {"schema": E}
    id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    codigo: Mapped[str] = mapped_column(String(30))
    nombre: Mapped[str] = mapped_column(String(60))


class ReglaORM(Base):
    __tablename__ = "reglas_negocio"
    __table_args__ = {"schema": E}
    clave: Mapped[str] = mapped_column(String(40), primary_key=True)
    vigente_desde: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    valor: Mapped[Decimal] = mapped_column(Numeric(12, 2))


class AliadoORM(Base):
    __tablename__ = "aliados"
    __table_args__ = {"schema": E}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    usuario_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True))
    nombre_comercial: Mapped[str] = mapped_column(String(120))
    categoria_id: Mapped[int] = mapped_column(SmallInteger, ForeignKey(f"{E}.categorias.id"))
    distrito: Mapped[str] = mapped_column(String(80))
    descripcion: Mapped[str | None] = mapped_column(Text)
    logo_url: Mapped[str | None] = mapped_column(String(500))
    calificacion: Mapped[Decimal | None] = mapped_column(Numeric(2, 1))
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class ServicioORM(Base):
    __tablename__ = "servicios"
    __table_args__ = {"schema": E}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    aliado_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{E}.aliados.id"))
    nombre: Mapped[str] = mapped_column(String(120))
    precio_desde: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    activo: Mapped[bool] = mapped_column(Boolean, default=True)


class ClienteORM(Base):
    __tablename__ = "clientes"
    __table_args__ = {"schema": E}
    usuario_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    negocio_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True))
    nombre: Mapped[str] = mapped_column(String(120))
    distrito: Mapped[str] = mapped_column(String(80), default="")
    rubro: Mapped[str | None] = mapped_column(String(60))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class SolicitudORM(Base):
    __tablename__ = "solicitudes"
    __table_args__ = {"schema": E}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    aliado_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{E}.aliados.id"))
    emprendedor_usuario_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True))
    negocio_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True))
    detalle: Mapped[str] = mapped_column(Text)
    fecha_deseada: Mapped[date | None] = mapped_column(Date)
    presupuesto: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    estado: Mapped[str] = mapped_column(est_sol, default="pendiente")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class RespuestaORM(Base):
    __tablename__ = "respuestas"
    __table_args__ = {"schema": E}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    solicitud_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{E}.solicitudes.id"))
    precio: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    fecha_propuesta: Mapped[date | None] = mapped_column(Date)
    mensaje: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class TrabajoORM(Base):
    __tablename__ = "trabajos"
    __table_args__ = {"schema": E}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    solicitud_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{E}.solicitudes.id"))
    monto: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    cerrado_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class ComisionORM(Base):
    __tablename__ = "comisiones"
    __table_args__ = {"schema": E}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    trabajo_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{E}.trabajos.id"))
    porcentaje: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    monto: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    estado: Mapped[str] = mapped_column(est_com, default="pendiente")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class AnuncioORM(Base):
    __tablename__ = "anuncios"
    __table_args__ = {"schema": E}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    aliado_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{E}.aliados.id"))
    categoria_id: Mapped[int] = mapped_column(SmallInteger, ForeignKey(f"{E}.categorias.id"))
    titulo: Mapped[str] = mapped_column(String(80))
    distrito: Mapped[str] = mapped_column(String(80))
    semanas: Mapped[int] = mapped_column(SmallInteger)
    presupuesto: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    estado: Mapped[str] = mapped_column(est_anu, default="borrador")
    motivo_rechazo: Mapped[str | None] = mapped_column(Text)
    aprobado_por: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    inicia_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    termina_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    revisado_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class InteraccionORM(Base):
    __tablename__ = "anuncio_interacciones"
    __table_args__ = {"schema": E}
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    anuncio_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{E}.anuncios.id"))
    tipo: Mapped[str] = mapped_column(tipo_int)
    usuario_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class EventoProcesadoORM(Base):
    __tablename__ = "eventos_procesados"
    __table_args__ = {"schema": E}
    event_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    procesado_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
