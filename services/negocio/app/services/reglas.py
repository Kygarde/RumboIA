"""Reglas de validación del onboarding (HU-005 a HU-008). Sin dependencias de framework."""
from __future__ import annotations

from decimal import Decimal, InvalidOperation

OBLIGATORIO = "Este dato es obligatorio"
MONTO_INVALIDO = "Ingresa un monto válido en soles"

ANTIGUEDADES = {"menos_1_anio", "1_a_3_anios", "mas_3_anios"}
CANALES = {"instagram", "whatsapp", "ferias", "tienda", "delivery"}
OBJETIVOS = {"primeras_ventas", "clientes_frecuentes", "subir_precio"}
RADIO_MIN, RADIO_MAX = Decimal("0.5"), Decimal("10")
MAX_PRODUCTOS = 50

# 43 distritos de Lima Metropolitana + Callao (MVP: Lima, ver 01_VISION_Y_ALCANCE)
DISTRITOS = (
    "Ancón", "Ate", "Barranco", "Breña", "Carabayllo", "Chaclacayo", "Chorrillos", "Cieneguilla", "Comas",
    "El Agustino", "Independencia", "Jesús María", "La Molina", "La Victoria", "Lima", "Lince", "Los Olivos",
    "Lurigancho", "Lurín", "Magdalena del Mar", "Miraflores", "Pachacámac", "Pucusana", "Pueblo Libre",
    "Puente Piedra", "Punta Hermosa", "Punta Negra", "Rímac", "San Bartolo", "San Borja", "San Isidro",
    "San Juan de Lurigancho", "San Juan de Miraflores", "San Luis", "San Martín de Porres", "San Miguel",
    "Santa Anita", "Santa María del Mar", "Santa Rosa", "Santiago de Surco", "Surquillo", "Villa El Salvador",
    "Villa María del Triunfo", "Callao", "Bellavista", "Carmen de la Legua", "La Perla", "La Punta", "Ventanilla",
    "Mi Perú",
)
_DISTRITOS = set(DISTRITOS)


def monto(valor, campo: str, errores: list[dict], minimo: Decimal = Decimal("0"), estricto: bool = False,
          maximo: Decimal = Decimal("9999999999.99")) -> Decimal | None:
    """Convierte a soles con 2 decimales. Rechaza negativos, letras y montos con más de 2 decimales."""
    try:
        d = Decimal(str(valor))
    except (InvalidOperation, ValueError, TypeError):
        errores.append({"campo": campo, "mensaje": MONTO_INVALIDO})
        return None
    if not d.is_finite() or d < minimo or (estricto and d == minimo) or d > maximo or d != d.quantize(Decimal("0.01")):
        errores.append({"campo": campo, "mensaje": MONTO_INVALIDO})
        return None
    return d.quantize(Decimal("0.01"))


def texto(valor: str | None, campo: str, errores: list[dict], maximo: int) -> str | None:
    v = (valor or "").strip()
    if not v:
        errores.append({"campo": campo, "mensaje": OBLIGATORIO})
        return None
    if len(v) > maximo:
        errores.append({"campo": campo, "mensaje": f"Máximo {maximo} caracteres"})
        return None
    return v


def distrito_valido(valor: str | None, campo: str, errores: list[dict]) -> str | None:
    v = texto(valor, campo, errores, 80)
    if v and v not in _DISTRITOS:
        errores.append({"campo": campo, "mensaje": "Elige un distrito de Lima o Callao"})
        return None
    return v


def margen_pct(costo: Decimal, precio: Decimal) -> Decimal:
    """Igual a la columna generada negocio.productos.margen_pct: (precio - costo) / precio * 100."""
    return ((precio - costo) / precio * 100).quantize(Decimal("0.01"))
