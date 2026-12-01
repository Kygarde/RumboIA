from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal

ETAPAS = ("Buscando competencia", "Analizando reseñas y precios", "Calculando tu posicionamiento", "Armando tu diagnóstico 4P")
P_ORDEN = ("producto", "precio", "plaza", "promocion")


@dataclass
class Analisis:
    id: uuid.UUID
    usuario_id: uuid.UUID
    negocio_id: uuid.UUID
    radio_km: Decimal
    snapshot: dict
    estado: str = "pendiente"            # pendiente | escaneando | analizando | completado | fallido
    etapa: int = 0                        # etapas terminadas (0..4)
    fuente: str | None = None             # maps_grounding | dataset_semilla
    error_codigo: str | None = None
    intentos: int = 0
    competidores: int = 0
    iniciado_at: datetime | None = None
    completado_at: datetime | None = None
    created_at: datetime | None = None


@dataclass
class Competidor:
    nombre: str
    lat: float | None
    lng: float | None
    distancia_km: float
    precio_promedio: Decimal | None
    calificacion: float | None
    num_resenas: int | None
    amenaza: str = "baja"
    fuente_ref: str | None = None
    id: uuid.UUID = field(default_factory=uuid.uuid4)


@dataclass
class Posicionamiento:
    x_precio: float
    y_calidad: float
    cuadrante: str                        # premium | valor | economico | riesgo
    lectura: str
    es_referencial: bool
    competidores: list[tuple[float, float]] = field(default_factory=list)


@dataclass
class Hallazgo:
    texto: str
    evidencia: str


@dataclass
class DiagnosticoP:
    p: str
    puntaje: int
    hallazgos: list[Hallazgo]


@dataclass
class LlamadaIA:
    analisis_id: uuid.UUID | None
    tipo: str                              # escaneo | posicionamiento | diagnostico | ...
    modelo: str
    tokens_in: int
    tokens_out: int
    duracion_ms: int
    exito: bool
    error: str | None = None


@dataclass
class RespuestaIA:
    texto: str
    modelo: str
    tokens_in: int = 0
    tokens_out: int = 0
