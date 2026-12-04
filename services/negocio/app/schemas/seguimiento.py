"""DTO del seguimiento (contrato: contracts/openapi/gateway-v1.yaml · VentaIn, Seguimiento)."""
from __future__ import annotations

import uuid
from datetime import date

from pydantic import BaseModel, ConfigDict


class VentaIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    monto: float | str | None = None     # se valida en servicios para dar el mensaje de la HU-019 esc. 3
    producto_id: uuid.UUID | None = None
    fecha: str | None = None


class PuntoSerie(BaseModel):
    semana: int
    real: int | None
    meta: int


class VentaOut(BaseModel):
    id: uuid.UUID
    monto: float
    fecha: date
    producto: str | None


class SeguimientoOut(BaseModel):
    plan_id: uuid.UUID
    pedidos: int
    pedidos_meta: int
    ventas_total: float
    avance_pct: float
    semana_actual: int
    terminado: bool
    inicio: date
    fin: date
    inversion_usada: float
    inversion_total: float
    serie: list[PuntoSerie]
    sugerencia: str | None
    estrategia_principal: str | None
    recientes: list[VentaOut]
