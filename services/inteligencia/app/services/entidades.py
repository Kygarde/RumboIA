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


# ====================================================================== Iteración 3C · plan (HU-013 a HU-016)
@dataclass
class Estrategia:
    p: str
    descripcion: str
    id: uuid.UUID = field(default_factory=uuid.uuid4)


@dataclass
class Accion:
    descripcion: str
    semana: int                            # 1..4
    costo_estimado: Decimal
    canal: str                             # se agrupa por canal en la recomendación de inversión (HU-015)
    p: str                                 # P de la estrategia; las promociones agregadas usan «promocion»
    estrategia_id: uuid.UUID | None = None
    promocion_id: uuid.UUID | None = None
    completada: bool = False
    id: uuid.UUID = field(default_factory=uuid.uuid4)


@dataclass
class Inversion:
    monto_total: Decimal
    pct_capital: Decimal
    retorno_min: Decimal
    retorno_max: Decimal
    distribucion: list[tuple[str, Decimal]] = field(default_factory=list)


@dataclass
class VersionPlan:
    plan_id: uuid.UUID
    numero: int
    origen: str                            # generado | ajustado | regenerado
    objetivo: str
    pedidos_meta: int
    estrategias: list[Estrategia] = field(default_factory=list)
    acciones: list[Accion] = field(default_factory=list)
    inversion: Inversion | None = None
    motivo_ajuste: str | None = None
    id: uuid.UUID = field(default_factory=uuid.uuid4)
    created_at: datetime | None = None


@dataclass
class Plan:
    id: uuid.UUID
    usuario_id: uuid.UUID
    negocio_id: uuid.UUID
    analisis_id: uuid.UUID
    estado: str = "borrador"               # borrador | aprobado | archivado
    version_actual: int = 0                # 0 = la primera versión todavía se está generando o falló
    generando_desde: datetime | None = None
    error_codigo: str | None = None
    aprobado_at: datetime | None = None
    created_at: datetime | None = None


@dataclass
class Promocion:
    titulo: str
    justificacion: str
    tipo: str                              # precio | temporada | clientes_nuevos
    costo_estimado: Decimal
    basada_en_resenas: bool
    id: uuid.UUID = field(default_factory=uuid.uuid4)


# ====================================================================== Iteración 4A · megaprompt (HU-017, HU-018)
@dataclass
class Exportacion:
    plan_id: uuid.UUID
    version_id: uuid.UUID
    usuario_id: uuid.UUID
    ia_destino: str
    tarea: str
    contenido_md: str
    palabras: int
    secciones: list[str]
    id: uuid.UUID = field(default_factory=uuid.uuid4)
    created_at: datetime | None = None
