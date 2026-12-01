"""Mapeo ORM del esquema `identidad` (ver docs/modelo_datos/esquema_v1.sql)."""
import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import CITEXT, INET, UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

ESQUEMA = "identidad"


class Base(DeclarativeBase):
    pass


rol_enum = Enum("emprendedor", "aliado", "admin", name="rol_usuario", schema=ESQUEMA, create_type=False)
estado_enum = Enum("activo", "bloqueado", "eliminado", name="estado_usuario", schema=ESQUEMA, create_type=False)


class UsuarioORM(Base):
    __tablename__ = "usuarios"
    __table_args__ = {"schema": ESQUEMA}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    email: Mapped[str] = mapped_column(CITEXT)
    password_hash: Mapped[str] = mapped_column(Text)
    nombre: Mapped[str] = mapped_column(String(120))
    rol: Mapped[str] = mapped_column(rol_enum)
    estado: Mapped[str] = mapped_column(estado_enum, default="activo")
    acepto_terminos_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    bloqueado_hasta: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class SesionORM(Base):
    __tablename__ = "sesiones"
    __table_args__ = {"schema": ESQUEMA}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    usuario_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.usuarios.id", ondelete="CASCADE"))
    jti: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), unique=True)
    expira_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    revocada_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ip: Mapped[str | None] = mapped_column(INET)
    user_agent: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class IntentoLoginORM(Base):
    __tablename__ = "intentos_login"
    __table_args__ = {"schema": ESQUEMA}
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(CITEXT)
    exito: Mapped[bool] = mapped_column(Boolean)
    ip: Mapped[str | None] = mapped_column(INET)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
