"""DTO de salida (contrato: contracts/openapi/gateway-v1.yaml)."""
from __future__ import annotations

import uuid
from typing import Literal

from pydantic import BaseModel, ConfigDict


class Etapa(BaseModel):
    nombre: str
    estado: Literal["hecha", "en_curso", "pendiente"]
    detalle: str


class EstadoAnalisisOut(BaseModel):
    id: uuid.UUID
    estado: Literal["pendiente", "escaneando", "analizando", "completado", "fallido"]
    progreso_pct: int
    etapas: list[Etapa]
    competidores_encontrados: int
    error_codigo: str | None
    radio_km: float
    fuente: str | None
    centro_lat: float
    centro_lng: float


class CompetidorOut(BaseModel):
    id: uuid.UUID
    nombre: str
    lat: float | None
    lng: float | None
    distancia_km: float
    precio_promedio: float | None
    calificacion: float | None
    num_resenas: int | None
    amenaza: Literal["alta", "media", "baja"]
    fuente_url: str | None = None   # ADR-027: enlace de Google Maps (atribución obligatoria); None en el dataset semilla


class PuntoOut(BaseModel):
    x: float
    y: float


class PosicionamientoOut(BaseModel):
    x_precio: float
    y_calidad: float
    cuadrante: Literal["premium", "valor", "economico", "riesgo"]
    lectura: str
    es_referencial: bool
    competidores: list[PuntoOut]


class HallazgoOut(BaseModel):
    texto: str
    evidencia: str


class DiagnosticoPOut(BaseModel):
    p: Literal["producto", "precio", "plaza", "promocion"]
    puntaje: int
    hallazgos: list[HallazgoOut]


class AmpliarIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    radio_km: float | str | None = None
