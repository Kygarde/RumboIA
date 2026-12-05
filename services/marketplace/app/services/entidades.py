"""Entidades del dominio de svc-marketplace (sin dependencias de framework ni de BD)."""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal


@dataclass
class Aliado:
    id: uuid.UUID
    usuario_id: uuid.UUID
    nombre_comercial: str
    categoria: str                    # código: fotografia, diseno, delivery, empaques, imprenta, otros
    distrito: str
    descripcion: str | None = None
    calificacion: Decimal | None = None
    precio_desde: Decimal | None = None   # el menor precio de sus servicios activos
    activo: bool = True


@dataclass
class Cliente:
    """Copia mínima del negocio del emprendedor, armada desde OnboardingCompletado (no se lee la BD de svc-negocio)."""
    usuario_id: uuid.UUID
    negocio_id: uuid.UUID
    nombre: str
    distrito: str
    rubro: str | None = None


@dataclass
class Respuesta:
    precio: Decimal
    fecha_propuesta: date | None = None
    mensaje: str | None = None
    created_at: datetime | None = None


@dataclass
class Solicitud:
    aliado_id: uuid.UUID
    emprendedor_usuario_id: uuid.UUID
    negocio_id: uuid.UUID
    detalle: str
    fecha_deseada: date | None = None
    presupuesto: Decimal | None = None
    estado: str = "pendiente"         # pendiente | respondida | aceptada | rechazada | cerrada | cancelada
    id: uuid.UUID = field(default_factory=uuid.uuid4)
    created_at: datetime | None = None
    respuesta: Respuesta | None = None
    monto_cerrado: Decimal | None = None
    # solo para mostrar (se completan al leer)
    aliado_nombre: str | None = None
    cliente_nombre: str | None = None


@dataclass
class Cierre:
    trabajo_id: uuid.UUID
    solicitud_id: uuid.UUID
    monto: Decimal
    comision_pct: Decimal
    comision_monto: Decimal
    cerrado_at: datetime


@dataclass
class Anuncio:
    aliado_id: uuid.UUID
    titulo: str
    categoria: str
    distrito: str
    semanas: int
    presupuesto: Decimal
    estado: str = "en_revision"       # borrador | en_revision | activo | rechazado | finalizado
    id: uuid.UUID = field(default_factory=uuid.uuid4)
    motivo_rechazo: str | None = None
    aprobado_por: uuid.UUID | None = None
    inicia_at: datetime | None = None
    termina_at: datetime | None = None
    created_at: datetime | None = None
    revisado_at: datetime | None = None
    impresiones: int = 0
    clics: int = 0
    aliado_nombre: str | None = None


@dataclass
class Panel:
    solicitudes_nuevas: int
    trabajos_cerrados: int
    ingresos_mes: Decimal
    comision_mes: Decimal
    anuncio_activo: Anuncio | None
    avisos: list[str]
