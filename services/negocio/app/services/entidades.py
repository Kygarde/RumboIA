from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal

from .reglas import margen_pct


@dataclass
class Negocio:
    id: uuid.UUID
    usuario_id: uuid.UUID
    nombre: str | None = None
    rubro: str = "reposteria"
    distrito: str | None = None
    antiguedad: str | None = None
    canales: list[str] = field(default_factory=list)
    onboarding_paso: int = 0
    onboarding_completado_at: datetime | None = None


@dataclass
class Producto:
    id: uuid.UUID
    negocio_id: uuid.UUID
    nombre: str
    costo: Decimal
    precio: Decimal
    foto_url: str | None = None

    @property
    def margen_pct(self) -> Decimal:
        return margen_pct(self.costo, self.precio)

    @property
    def a_perdida(self) -> bool:  # HU-006 esc. 2
        return self.precio < self.costo


@dataclass
class Finanzas:
    capital: Decimal
    presupuesto_mensual: Decimal
    objetivo: str


@dataclass
class Zona:
    radio_km: Decimal
    lat: Decimal | None = None
    lng: Decimal | None = None
    distrito_respaldo: str | None = None


@dataclass
class EstadoOnboarding:
    negocio: Negocio
    productos: int
    finanzas: Finanzas | None
    zona: Zona | None


# ====================================================================== Iteración 4A · seguimiento (HU-019)
@dataclass
class Meta:
    """Meta del plan aprobado: llega en el evento PlanAprobado (svc-negocio no lee la BD de inteligencia)."""
    plan_id: uuid.UUID
    negocio_id: uuid.UUID
    pedidos_meta: int
    inicio: date
    fin: date
    inversion_total: Decimal
    inversion_por_semana: list[Decimal] = field(default_factory=list)   # 4 valores
    estrategia_principal: str | None = None
    aprobado_at: datetime | None = None


@dataclass
class Venta:
    id: uuid.UUID
    negocio_id: uuid.UUID
    plan_id: uuid.UUID | None
    monto: Decimal
    fecha: date
    producto_id: uuid.UUID | None = None
    producto_nombre: str | None = None
