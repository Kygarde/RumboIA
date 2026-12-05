"""Reglas del seguimiento de ventas contra la meta (HU-019). Funciones puras: se prueban sin BD."""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

LIMA = timezone(timedelta(hours=-5))
UMBRAL_REFUERZO = 70          # HU-019 esc. 2: por debajo del 70% de la meta…
SEMANA_REFUERZO = 3           # …desde la semana 3
MONTO_INVALIDO = "Ingresa un monto mayor a 0"


def hoy_lima(ahora: datetime) -> date:
    return ahora.astimezone(LIMA).date()


def semana_de(fecha: date, inicio: date) -> int:
    """Semana del plan (1..4) a la que pertenece una fecha. Antes del inicio cuenta como la 1; después del fin, la 4."""
    return min(4, max(1, (fecha - inicio).days // 7 + 1))


def meta_acumulada(pedidos_meta: int, semana: int) -> int:
    """La meta se reparte en partes iguales por semana (línea punteada de la pantalla 19)."""
    return round(pedidos_meta * semana / 4)


def avance_pct(pedidos: int, pedidos_meta: int) -> float:
    """A-16: pedidos registrados ÷ pedidos meta × 100."""
    return round(pedidos / pedidos_meta * 100, 1) if pedidos_meta else 0.0


def serie(fechas: list[date], inicio: date, pedidos_meta: int, semana_actual: int) -> list[dict]:
    """Real acumulado por semana (solo hasta la semana actual) contra la meta acumulada."""
    por_semana = [0, 0, 0, 0]
    for f in fechas:
        por_semana[semana_de(f, inicio) - 1] += 1
    out, acum = [], 0
    for s in range(1, 5):
        acum += por_semana[s - 1]
        out.append({"semana": s, "real": acum if s <= semana_actual else None, "meta": meta_acumulada(pedidos_meta, s)})
    return out


def inversion_por_semana(total: Decimal, semanas: list[Decimal] | None) -> list[Decimal]:
    """Lo que el cronograma invierte cada semana. Eventos antiguos sin el detalle: el total en partes iguales."""
    if semanas and len(semanas) == 4:
        return [Decimal(str(x)) for x in semanas]
    cuarto = (Decimal(str(total)) / 4).quantize(Decimal("0.01"))
    return [cuarto, cuarto, cuarto, Decimal(str(total)) - 3 * cuarto]


def sugerencia(semana_actual: int, pct: float, estrategia: str | None) -> str | None:
    """HU-019 esc. 2: desde la semana 3 y por debajo del 70% de la meta, sugerir un refuerzo."""
    if semana_actual < SEMANA_REFUERZO or pct >= UMBRAL_REFUERZO:
        return None
    foco = f"«{estrategia}»" if estrategia else "la estrategia principal de tu plan"
    return f"Vas al {pct:g}% de tu meta. Refuerza {foco} esta semana."
