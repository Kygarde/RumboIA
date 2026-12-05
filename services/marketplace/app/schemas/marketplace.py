"""DTO de entrada y salida = contrato OpenAPI (contracts/openapi/gateway-v1.yaml)."""
import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field



class AliadoOut(BaseModel):
    id: uuid.UUID
    nombre_comercial: str
    categoria: str
    distrito: str
    calificacion: float | None = None
    precio_desde: float | None = None
    logo_url: str | None = None
    patrocinado: bool = False
    disponible: bool = True
    descripcion: str | None = None


class SolicitudIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    aliado_id: uuid.UUID
    detalle: str = Field(max_length=1000)          # el vacío lo valida el dominio con mensaje claro (HU-020 esc. 2)
    fecha_deseada: date | None = None
    presupuesto: float | None = Field(None, ge=0, le=99999999)


class RespuestaOut(BaseModel):
    precio: float
    fecha_propuesta: date | None = None
    mensaje: str | None = None


class SolicitudOut(BaseModel):
    id: uuid.UUID
    aliado_id: uuid.UUID
    aliado: str
    cliente: str
    detalle: str
    estado: Literal["pendiente", "respondida", "aceptada", "rechazada", "cerrada", "cancelada"]
    fecha_deseada: date | None = None
    presupuesto: float | None = None
    respuesta: RespuestaOut | None = None
    monto_cerrado: float | None = None
    created_at: datetime


class RespuestaIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    precio: float = Field(gt=0, le=99999999)
    fecha_propuesta: date | None = None
    mensaje: str | None = Field(None, max_length=1000)


class CierreIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    monto: float = Field(gt=0, le=99999999)


class CierreOut(BaseModel):
    trabajo_id: uuid.UUID
    monto: float
    comision_pct: float
    comision_monto: float


class AnuncioIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    titulo: str = Field(max_length=80)
    categoria: str
    distrito: str = Field(max_length=80)
    semanas: int
    presupuesto: float = Field(ge=0, le=99999999)
    enviar: bool = True                 # false = «Guardar borrador»


class AnuncioOut(BaseModel):
    id: uuid.UUID
    titulo: str
    categoria: str
    distrito: str
    semanas: int
    presupuesto: float
    estado: Literal["borrador", "en_revision", "activo", "rechazado", "finalizado"]
    motivo_rechazo: str | None = None
    impresiones: int = 0
    clics: int = 0
    inicia_at: datetime | None = None
    termina_at: datetime | None = None
    aliado: str | None = None
    created_at: datetime | None = None


class AnuncioPatrocinadoOut(BaseModel):
    anuncio_id: uuid.UUID
    aliado: AliadoOut
    titulo: str
    etiqueta: Literal["Patrocinado"] = "Patrocinado"     # RN-05


class InteraccionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tipo: Literal["impresion", "clic"]


class RechazoIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    motivo: str | None = Field(None, max_length=500)    # el vacío lo valida el dominio (HU-024 esc. 2)


class PanelOut(BaseModel):
    aliado: str
    solicitudes_nuevas: int
    trabajos_cerrados: int
    ingresos_mes: float
    comision_mes: float
    anuncio_activo: AnuncioOut | None = None
    avisos: list[str] = []
