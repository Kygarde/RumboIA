"""DTO de entrada/salida (contrato: contracts/openapi/gateway-v1.yaml).
Los montos llegan como texto o número y se validan en la capa de servicios para dar mensajes de negocio (HU-007 esc. 3)."""
from __future__ import annotations

import uuid
from typing import Literal

from pydantic import BaseModel, ConfigDict

Monto = float | str | None


class Entrada(BaseModel):
    model_config = ConfigDict(extra="forbid")


class PerfilNegocioIn(Entrada):
    nombre: str | None = None
    distrito: str | None = None
    antiguedad: str | None = None
    canales: list[str] | None = None


class ProductoIn(Entrada):
    nombre: str | None = None
    costo: Monto = None
    precio: Monto = None
    foto_url: str | None = None


class FinanzasIn(Entrada):
    capital: Monto = None
    presupuesto_mensual: Monto = None
    objetivo: str | None = None


class ZonaIn(Entrada):
    lat: float | None = None
    lng: float | None = None
    radio_km: Monto = None
    distrito_respaldo: str | None = None


class FinanzasOut(BaseModel):
    capital: float
    presupuesto_mensual: float
    objetivo: Literal["primeras_ventas", "clientes_frecuentes", "subir_precio"]


class ZonaOut(BaseModel):
    lat: float | None
    lng: float | None
    radio_km: float
    distrito_respaldo: str | None


class NegocioOut(BaseModel):
    id: uuid.UUID
    nombre: str | None
    rubro: str
    distrito: str | None
    antiguedad: str | None
    canales: list[str]
    onboarding_paso: int
    onboarding_completado: bool
    productos: int
    finanzas: FinanzasOut | None
    zona: ZonaOut | None


class ProductoOut(BaseModel):
    id: uuid.UUID
    nombre: str
    costo: float
    precio: float
    margen_pct: float
    a_perdida: bool
    foto_url: str | None


class CompletarOut(BaseModel):
    analisis_id: uuid.UUID
