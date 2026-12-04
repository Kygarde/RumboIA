"""Mapeo ORM del esquema `inteligencia` (ver docs/modelo_datos/esquema_v1.sql, sección 3). Análisis (3B) y plan (3C)."""
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, Numeric, SmallInteger, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

ESQUEMA = "inteligencia"


class Base(DeclarativeBase):
    pass


def _enum(nombre: str, *valores: str) -> Enum:
    return Enum(*valores, name=nombre, schema=ESQUEMA, create_type=False)


estado_enum = _enum("estado_analisis", "pendiente", "escaneando", "analizando", "completado", "fallido")
fuente_enum = _enum("fuente_datos", "maps_grounding", "dataset_semilla")
amenaza_enum = _enum("nivel_amenaza", "alta", "media", "baja")
cuadrante_enum = _enum("cuadrante", "premium", "valor", "economico", "riesgo")
p_enum = _enum("p_marketing", "producto", "precio", "plaza", "promocion")
tipo_ia_enum = _enum("tipo_llamada_ia", "escaneo", "posicionamiento", "diagnostico", "plan", "promociones", "megaprompt")
estado_plan_enum = _enum("estado_plan", "borrador", "aprobado", "archivado")
origen_enum = _enum("origen_version", "generado", "ajustado", "regenerado")
tipo_promo_enum = _enum("tipo_promocion", "precio", "temporada", "clientes_nuevos")
ia_destino_enum = _enum("ia_destino", "generico", "chatgpt", "gemini", "claude")
seccion_enum = _enum("seccion_prompt", "perfil", "posicionamiento", "analisis_4p", "plan", "presupuesto")


class AnalisisORM(Base):
    __tablename__ = "analisis"
    __table_args__ = {"schema": ESQUEMA}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    negocio_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True))
    usuario_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True))
    estado: Mapped[str] = mapped_column(estado_enum, default="pendiente")
    etapa: Mapped[int] = mapped_column(SmallInteger, default=0)
    intentos: Mapped[int] = mapped_column(SmallInteger, default=0)
    fuente: Mapped[str | None] = mapped_column(fuente_enum)
    radio_km: Mapped[Decimal] = mapped_column(Numeric(4, 1))
    snapshot_negocio: Mapped[dict] = mapped_column(JSONB)
    error_codigo: Mapped[str | None] = mapped_column(String(20))
    iniciado_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completado_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class CompetidorORM(Base):
    __tablename__ = "competidores"
    __table_args__ = {"schema": ESQUEMA}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    analisis_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.analisis.id"))
    nombre: Mapped[str] = mapped_column(String(160))
    lat: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))
    lng: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))
    distancia_km: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    precio_promedio: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    calificacion: Mapped[Decimal | None] = mapped_column(Numeric(2, 1))
    num_resenas: Mapped[int | None] = mapped_column(Integer)
    amenaza: Mapped[str] = mapped_column(amenaza_enum)
    fuente_ref: Mapped[str | None] = mapped_column(String(255))


class PosicionamientoORM(Base):
    __tablename__ = "posicionamientos"
    __table_args__ = {"schema": ESQUEMA}
    analisis_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.analisis.id"), primary_key=True)
    x_precio: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    y_calidad: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    cuadrante: Mapped[str] = mapped_column(cuadrante_enum)
    lectura: Mapped[str] = mapped_column(Text)
    es_referencial: Mapped[bool] = mapped_column(Boolean)
    puntos: Mapped[list] = mapped_column(JSONB, default=list)


class DiagnosticoORM(Base):
    __tablename__ = "diagnosticos_4p"
    __table_args__ = {"schema": ESQUEMA}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    analisis_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.analisis.id"))
    p: Mapped[str] = mapped_column(p_enum)
    puntaje: Mapped[int] = mapped_column(SmallInteger)


class HallazgoORM(Base):
    __tablename__ = "hallazgos"
    __table_args__ = {"schema": ESQUEMA}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    diagnostico_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.diagnosticos_4p.id"))
    texto: Mapped[str] = mapped_column(Text)
    evidencia: Mapped[str] = mapped_column(Text)


class LlamadaIAORM(Base):
    __tablename__ = "llamadas_ia"
    __table_args__ = {"schema": ESQUEMA}
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    analisis_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.analisis.id"))
    tipo: Mapped[str] = mapped_column(tipo_ia_enum)
    modelo: Mapped[str] = mapped_column(String(60))
    tokens_in: Mapped[int] = mapped_column(Integer)
    tokens_out: Mapped[int] = mapped_column(Integer)
    duracion_ms: Mapped[int] = mapped_column(Integer)
    exito: Mapped[bool] = mapped_column(Boolean)
    error: Mapped[str | None] = mapped_column(String(255))


class EventoProcesadoORM(Base):
    __tablename__ = "eventos_procesados"
    __table_args__ = {"schema": ESQUEMA}
    event_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    procesado_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


# ====================================================================== Iteración 3C · plan
class PromocionORM(Base):
    __tablename__ = "promociones"
    __table_args__ = {"schema": ESQUEMA}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    analisis_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.analisis.id"))
    titulo: Mapped[str] = mapped_column(String(120))
    justificacion: Mapped[str] = mapped_column(Text)
    tipo: Mapped[str] = mapped_column(tipo_promo_enum)
    costo_estimado: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    basada_en_resenas: Mapped[bool] = mapped_column(Boolean, default=False)


class PlanORM(Base):
    __tablename__ = "planes"
    __table_args__ = {"schema": ESQUEMA}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    usuario_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True))
    negocio_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True))
    analisis_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.analisis.id"))
    estado: Mapped[str] = mapped_column(estado_plan_enum, default="borrador")
    version_actual: Mapped[int] = mapped_column(SmallInteger, default=0)
    generando_desde: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error_codigo: Mapped[str | None] = mapped_column(String(20))
    aprobado_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class VersionPlanORM(Base):
    __tablename__ = "versiones_plan"
    __table_args__ = {"schema": ESQUEMA}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    plan_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.planes.id"))
    numero: Mapped[int] = mapped_column(SmallInteger)
    origen: Mapped[str] = mapped_column(origen_enum)
    objetivo: Mapped[str] = mapped_column(Text)
    pedidos_meta: Mapped[int] = mapped_column(Integer)
    motivo_ajuste: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class EstrategiaORM(Base):
    __tablename__ = "estrategias"
    __table_args__ = {"schema": ESQUEMA}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    version_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.versiones_plan.id"))
    p: Mapped[str] = mapped_column(p_enum)
    descripcion: Mapped[str] = mapped_column(Text)


class AccionORM(Base):
    __tablename__ = "acciones"
    __table_args__ = {"schema": ESQUEMA}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    version_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.versiones_plan.id"))
    estrategia_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.estrategias.id"))
    promocion_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.promociones.id"))
    descripcion: Mapped[str] = mapped_column(Text)
    semana: Mapped[int] = mapped_column(SmallInteger)
    costo_estimado: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    canal: Mapped[str] = mapped_column(String(60))
    completada: Mapped[bool] = mapped_column(Boolean, default=False)


class InversionORM(Base):
    __tablename__ = "recomendaciones_inversion"
    __table_args__ = {"schema": ESQUEMA}
    version_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.versiones_plan.id"), primary_key=True)
    monto_total: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    pct_capital: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    retorno_min: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    retorno_max: Mapped[Decimal] = mapped_column(Numeric(12, 2))


class DistribucionORM(Base):
    __tablename__ = "distribucion_inversion"
    __table_args__ = {"schema": ESQUEMA}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    version_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.recomendaciones_inversion.version_id"))
    canal: Mapped[str] = mapped_column(String(60))
    monto: Mapped[Decimal] = mapped_column(Numeric(12, 2))


# ====================================================================== Iteración 4A · megaprompt
class ExportacionORM(Base):
    __tablename__ = "exportaciones_megaprompt"
    __table_args__ = {"schema": ESQUEMA}
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    plan_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.planes.id"))
    version_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.versiones_plan.id"))
    usuario_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True))
    ia_destino: Mapped[str] = mapped_column(ia_destino_enum)
    tarea: Mapped[str] = mapped_column(String(120))
    contenido_md: Mapped[str] = mapped_column(Text)
    palabras: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class ExportacionSeccionORM(Base):
    __tablename__ = "exportacion_secciones"
    __table_args__ = {"schema": ESQUEMA}
    exportacion_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey(f"{ESQUEMA}.exportaciones_megaprompt.id"),
                                                      primary_key=True)
    seccion: Mapped[str] = mapped_column(seccion_enum, primary_key=True)
