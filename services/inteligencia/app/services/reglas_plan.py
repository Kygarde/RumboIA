"""Reglas deterministas del plan (HU-013 a HU-016): tope de inversión (RN-03), límite de regeneraciones (RN-04),
reparto de costos, retorno estimado y validación de las respuestas de la IA. Funciones puras: se prueban sin BD."""
from __future__ import annotations

import json
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from decimal import ROUND_DOWN, Decimal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from .entidades import P_ORDEN, Accion, Inversion
from .reglas import RespuestaInvalida

TOPE_CAPITAL = Decimal("0.20")         # RN-03: nunca más del 20% del capital al mes
RESERVA_PROMOCIONES = Decimal("0.15")  # el plan deja 15% del monto libre para promociones (HU-016 esc. 2)
FACTOR_MENOS_PRESUPUESTO = Decimal("0.60")
LIMITE_GENERACIONES_DIA = 5            # RN-04: ajustes + regeneraciones por plan y por día
RETORNO_MIN, RETORNO_MAX = Decimal("2.3"), Decimal("3.2")   # ventas adicionales por sol invertido (referencial)
DEMORA_S = 60                          # HU-013 esc. 3
LIMA = timezone(timedelta(hours=-5))
AJUSTES = ("menos_presupuesto", "mas_rapido", "sin_delivery", "otro_objetivo")
AVISO_RETORNO = "Estimación referencial. Ajusta según tus resultados reales."
MESES = ("Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Setiembre", "Octubre", "Noviembre",
         "Diciembre")
D0 = Decimal("0")


def soles(v) -> Decimal:
    return Decimal(str(v)).quantize(Decimal("0.01"))


# ------------------------------------------------------------------ RN-03 · tope de inversión
def tope_inversion(capital, presupuesto) -> Decimal:
    """Monto máximo del mes = el menor entre el presupuesto declarado y el 20% del capital."""
    cap, pre = Decimal(str(capital or 0)), Decimal(str(presupuesto or 0))
    return soles(max(D0, min(pre, cap * TOPE_CAPITAL)))


def limite_acciones(tope: Decimal, ajustes: set[str]) -> Decimal:
    """Lo que pueden sumar las acciones del plan: el tope menos la reserva para promociones (y 60% si pide gastar menos)."""
    limite = tope * (1 - RESERVA_PROMOCIONES)
    if "menos_presupuesto" in ajustes:
        limite *= FACTOR_MENOS_PRESUPUESTO
    return limite.quantize(Decimal("1"), rounding=ROUND_DOWN)


def acotar_costos(acciones: list[Accion], limite: Decimal) -> list[Accion]:
    """HU-013 esc. 2: si la IA propone más de lo que se puede gastar, se reduce todo en la misma proporción.
    Nunca sube costos. Trabaja en soles enteros para que el cronograma se lea fácil."""
    total = sum((a.costo_estimado for a in acciones), D0)
    if total <= limite:
        return acciones
    if limite <= 0:
        for a in acciones:
            a.costo_estimado = soles(0)
        return acciones
    factor = limite / total
    for a in acciones:
        a.costo_estimado = soles((a.costo_estimado * factor).quantize(Decimal("1"), rounding=ROUND_DOWN))
    return acciones


def _decena(v: Decimal) -> Decimal:
    return soles((v / 10).quantize(Decimal("1")) * 10)


# ------------------------------------------------------------------ HU-015 · recomendación de inversión
def inversion(acciones: list[Accion], capital) -> Inversion:
    """El monto es lo que suman las acciones del plan (siempre ≤ tope RN-03). Se reparte por canal."""
    monto = soles(sum((a.costo_estimado for a in acciones), D0))
    cap = Decimal(str(capital or 0))
    pct = soles(min(Decimal("20"), monto / cap * 100)) if cap > 0 else soles(0)
    por_canal: dict[str, Decimal] = {}
    for a in acciones:
        if a.costo_estimado > 0:
            por_canal[a.canal] = por_canal.get(a.canal, D0) + a.costo_estimado
    dist = sorted(((c, soles(m)) for c, m in por_canal.items()), key=lambda x: (-x[1], x[0]))
    return Inversion(monto, pct, _decena(monto * RETORNO_MIN), _decena(monto * RETORNO_MAX), dist)


def retorno_por_semana(acciones: list[Accion], inv: Inversion) -> list[Decimal]:
    """Reparte el retorno medio según cuánto se invierte cada semana, acumulado (el efecto de una acción sigue)."""
    medio = (inv.retorno_min + inv.retorno_max) / 2
    if inv.monto_total <= 0:
        return [soles(0)] * 4
    acum, out = D0, []
    pesos = [sum((a.costo_estimado for a in acciones if a.semana == s), D0) for s in range(1, 5)]
    total_pesos = sum(acum + sum(pesos[:i + 1]) for i in range(4))
    for i in range(4):
        acum += pesos[i]
        out.append(_decena(medio * acum / total_pesos) if total_pesos else soles(0))
    return out


# ------------------------------------------------------------------ RN-04 · límite diario
def inicio_dia_lima(ahora: datetime) -> datetime:
    local = ahora.astimezone(LIMA)
    return local.replace(hour=0, minute=0, second=0, microsecond=0)


def restantes(generaciones_hoy: int) -> int:
    return max(0, LIMITE_GENERACIONES_DIA - generaciones_hoy)


def demorado(generando_desde: datetime | None, ahora: datetime) -> bool:
    return generando_desde is not None and (ahora - generando_desde).total_seconds() > DEMORA_S


# ------------------------------------------------------------------ HU-014 esc. 2 · comentario libre
def _sin_tildes(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")


def interpretar_comentario(texto: str | None) -> set[str]:
    """Traduce lo que escribe el emprendedor a ajustes que el sistema puede verificar.
    «Prefiero ferias, no delivery» → {sin_delivery, ferias}."""
    t = _sin_tildes(texto or "")
    out: set[str] = set()
    if re.search(r"\b(no|sin|nada de|evitar?)\b[^.]{0,25}\bdelivery\b", t) or re.search(r"\bdelivery\b[^.]{0,15}\bno\b", t):
        out.add("sin_delivery")
    if "feria" in t:
        out.add("ferias")
    if re.search(r"\b(menos|poco|bajo|reducir|barato)\b[^.]{0,20}\b(presupuesto|plata|dinero|gasto|inversion)", t):
        out.add("menos_presupuesto")
    if re.search(r"\b(rapido|pronto|urgente|ya)\b", t):
        out.add("mas_rapido")
    return out


def menciona_delivery(texto: str) -> bool:
    return "delivery" in _sin_tildes(texto)


# ------------------------------------------------------------------ validación de la IA
def _json(texto: str):
    """Acepta el JSON aunque venga envuelto en ```json …```."""
    limpio = texto.strip()
    if limpio.startswith("```"):
        limpio = limpio.strip("`")
        inicios = [i for i in (limpio.find("{"), limpio.find("[")) if i >= 0]
        limpio = limpio[min(inicios):] if inicios else limpio
    return json.loads(limpio)


class _EstrategiaIA(BaseModel):
    model_config = ConfigDict(extra="ignore")
    p: str
    descripcion: str = Field(min_length=5, max_length=160)

    @field_validator("p")
    @classmethod
    def _p(cls, v):
        if v not in P_ORDEN:
            raise ValueError("p inválida")
        return v


class _AccionIA(BaseModel):
    model_config = ConfigDict(extra="ignore")
    p: str
    descripcion: str = Field(min_length=5, max_length=200)
    semana: int = Field(ge=1, le=4)
    costo_estimado: float = Field(ge=0, le=100000)
    canal: str = Field(min_length=2, max_length=60)


class _PlanIA(BaseModel):
    model_config = ConfigDict(extra="ignore")
    objetivo: str = Field(min_length=10, max_length=200)
    pedidos_meta: int = Field(ge=1, le=10000)
    estrategias: list[_EstrategiaIA] = Field(min_length=3, max_length=3)
    acciones: list[_AccionIA] = Field(min_length=3, max_length=14)


def leer_plan(texto: str, ajustes: set[str]) -> tuple[str, int, list[tuple[str, str]], list[dict]]:
    """Valida la forma del plan y que respete lo que pidió el emprendedor. Lanza RespuestaInvalida."""
    try:
        d = _PlanIA.model_validate(_json(texto))
    except (ValueError, ValidationError) as e:
        raise RespuestaInvalida(str(e)[:200]) from e
    ps = [e.p for e in d.estrategias]
    if len(set(ps)) != 3:
        raise RespuestaInvalida("Las 3 estrategias deben ser de P distintas")
    if any(a.p not in ps for a in d.acciones):
        raise RespuestaInvalida("Hay acciones sin estrategia")
    if "sin_delivery" in ajustes and any(menciona_delivery(x) for x in
                                         [e.descripcion for e in d.estrategias] + [a.descripcion + " " + a.canal for a in d.acciones]):
        raise RespuestaInvalida("El plan sigue usando delivery aunque se pidió quitarlo")
    return (d.objetivo.strip(), d.pedidos_meta, [(e.p, e.descripcion.strip()) for e in d.estrategias],
            [a.model_dump() for a in d.acciones])


class _PromoIA(BaseModel):
    model_config = ConfigDict(extra="ignore")
    titulo: str = Field(min_length=3, max_length=120)
    justificacion: str = Field(min_length=5, max_length=300)
    tipo: str
    costo_estimado: float = Field(ge=0, le=100000)

    @field_validator("tipo")
    @classmethod
    def _tipo(cls, v):
        if v not in ("precio", "temporada", "clientes_nuevos"):
            raise ValueError("tipo inválido")
        return v


def leer_promociones(texto: str) -> list[dict]:
    """HU-016 esc. 1: al menos 3 promociones con su porqué y su costo."""
    try:
        crudo = _json(texto)
        lista = crudo.get("promociones") if isinstance(crudo, dict) else crudo
        ps = [_PromoIA.model_validate(x) for x in (lista or [])]
    except (ValueError, ValidationError, AttributeError) as e:
        raise RespuestaInvalida(str(e)[:200]) from e
    if not 3 <= len(ps) <= 6:
        raise RespuestaInvalida("Se esperan de 3 a 6 promociones")
    return [p.model_dump() for p in ps]


def hay_resenas(competidores) -> bool:
    return any(c.calificacion is not None and (c.num_resenas or 0) > 0 for c in competidores)
