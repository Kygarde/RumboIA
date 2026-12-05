"""DTO del plan (contrato: contracts/openapi/gateway-v1.yaml · Plan, Inversion, Promocion)."""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

P = Literal["producto", "precio", "plaza", "promocion"]


class EstrategiaOut(BaseModel):
    p: P
    descripcion: str


class AccionOut(BaseModel):
    id: uuid.UUID
    descripcion: str
    semana: int
    costo_estimado: float
    canal: str
    p: P
    promocion_id: uuid.UUID | None
    completada: bool


class PlanOut(BaseModel):
    id: uuid.UUID
    analisis_id: uuid.UUID
    estado: Literal["borrador", "aprobado", "archivado"]
    version: int
    objetivo: str
    pedidos_meta: int | None
    estrategias: list[EstrategiaOut]
    acciones: list[AccionOut]
    origen: Literal["generado", "ajustado", "regenerado"] | None
    motivo_ajuste: str | None
    generado_at: datetime | None
    aprobado_at: datetime | None
    regeneraciones_restantes_hoy: int
    puede_exportar: bool
    generando: bool
    demorado: bool
    error_codigo: str | None
    presupuesto_mensual: float
    inversion_total: float


class DistribucionOut(BaseModel):
    canal: str
    monto: float


class InversionOut(BaseModel):
    monto_total: float
    pct_capital: float
    tope: float
    capital: float
    distribucion: list[DistribucionOut]
    retorno_min: float
    retorno_max: float
    retorno_por_semana: list[float]
    aviso: str


class PromocionOut(BaseModel):
    id: uuid.UUID
    titulo: str
    justificacion: str
    tipo: Literal["precio", "temporada", "clientes_nuevos"]
    costo_estimado: float
    basada_en_resenas: bool
    en_plan: bool


class AjustePlanIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ajustes_rapidos: list[str] = Field(default_factory=list, max_length=4)
    comentario: str | None = None


class NuevoPlanIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    analisis_id: uuid.UUID | None = None


class AccionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    promocion_id: uuid.UUID
    semana: int | None = None


class MegapromptIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ia_destino: str | None = None
    secciones: list[str] = Field(default_factory=list, max_length=5)
    tarea: str | None = None


class MegapromptOut(BaseModel):
    id: uuid.UUID | None          # None en la vista previa: no se guarda
    plan_id: uuid.UUID
    ia_destino: str
    tarea: str
    secciones: list[str]
    contenido_md: str
    palabras: int
    created_at: datetime | None
