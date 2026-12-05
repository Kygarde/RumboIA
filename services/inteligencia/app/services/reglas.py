"""Reglas deterministas del análisis (sin IA): geografía, nivel de amenaza, posicionamiento y validación
de la respuesta de la IA. Funciones puras: se prueban sin BD."""
from __future__ import annotations

import json
import math
from statistics import mean

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from .entidades import P_ORDEN, Competidor, DiagnosticoP, Hallazgo

# Centro aproximado de cada distrito de Lima Metropolitana y Callao (HU-008 esc. 3: el análisis usa su centro).
# Precisión de ±1 km: suficiente para un radio de búsqueda de 0.5 a 10 km.
CENTROS: dict[str, tuple[float, float]] = {
    "Ancón": (-11.773, -77.176), "Ate": (-12.026, -76.921), "Barranco": (-12.149, -77.021), "Breña": (-12.059, -77.051),
    "Carabayllo": (-11.851, -77.039), "Chaclacayo": (-11.975, -76.770), "Chorrillos": (-12.169, -77.013),
    "Cieneguilla": (-12.108, -76.812), "Comas": (-11.935, -77.050), "El Agustino": (-12.043, -76.999),
    "Independencia": (-11.990, -77.050), "Jesús María": (-12.076, -77.047), "La Molina": (-12.087, -76.937),
    "La Victoria": (-12.072, -77.016), "Lima": (-12.046, -77.043), "Lince": (-12.084, -77.035),
    "Los Olivos": (-11.991, -77.072), "Lurigancho": (-11.997, -76.866), "Lurín": (-12.276, -76.871),
    "Magdalena del Mar": (-12.091, -77.070), "Miraflores": (-12.121, -77.030), "Pachacámac": (-12.230, -76.860),
    "Pucusana": (-12.481, -76.797), "Pueblo Libre": (-12.075, -77.064), "Puente Piedra": (-11.866, -77.077),
    "Punta Hermosa": (-12.335, -76.824), "Punta Negra": (-12.366, -76.795), "Rímac": (-12.027, -77.032),
    "San Bartolo": (-12.389, -76.778), "San Borja": (-12.101, -76.999), "San Isidro": (-12.097, -77.037),
    "San Juan de Lurigancho": (-11.977, -77.004), "San Juan de Miraflores": (-12.157, -76.972),
    "San Luis": (-12.076, -76.996), "San Martín de Porres": (-12.006, -77.083), "San Miguel": (-12.077, -77.091),
    "Santa Anita": (-12.044, -76.971), "Santa María del Mar": (-12.405, -76.774), "Santa Rosa": (-11.806, -77.161),
    "Santiago de Surco": (-12.145, -76.993), "Surquillo": (-12.113, -77.020), "Villa El Salvador": (-12.213, -76.937),
    "Villa María del Triunfo": (-12.162, -76.938), "Callao": (-12.056, -77.118), "Bellavista": (-12.062, -77.106),
    "Carmen de la Legua": (-12.041, -77.093), "La Perla": (-12.069, -77.120), "La Punta": (-12.072, -77.163),
    "Ventanilla": (-11.875, -77.134), "Mi Perú": (-11.855, -77.122),
}
CENTRO_LIMA = CENTROS["Lima"]


def punto_de(zona: dict, distrito: str | None) -> tuple[float, float]:
    """Pin del mapa o, si no hay, el centro del distrito de respaldo (o del distrito del perfil)."""
    if zona.get("lat") is not None and zona.get("lng") is not None:
        return float(zona["lat"]), float(zona["lng"])
    return CENTROS.get(zona.get("distrito_respaldo") or distrito or "", CENTRO_LIMA)


def distancia_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    """Haversine."""
    r = 6371.0
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def precio_promedio(productos: list[dict]) -> float | None:
    precios = [float(p["precio"]) for p in productos if p.get("precio")]
    return round(mean(precios), 2) if precios else None


# ------------------------------------------------------------------ HU-010 · nivel de amenaza
def amenaza(c: Competidor, radio_km: float, precio_propio: float | None) -> str:
    """Puntaje 0..1 = 40% cercanía + 35% precio parecido al tuyo + 25% calificación.
    Alta ≥ 0.62 · Media ≥ 0.45 · Baja el resto (regla explicable en la sustentación)."""
    cercania = max(0.0, 1 - c.distancia_km / max(radio_km, 0.1))
    if c.precio_promedio is not None and precio_propio:
        parecido = max(0.0, 1 - abs(float(c.precio_promedio) - precio_propio) / precio_propio)
    else:
        parecido = 0.5
    calidad = min(1.0, max(0.0, ((c.calificacion or 3.5) - 3) / 2))
    s = 0.40 * cercania + 0.35 * parecido + 0.25 * calidad
    return "alta" if s >= 0.62 else "media" if s >= 0.45 else "baja"


# ------------------------------------------------------------------ HU-011 · posicionamiento
def _rango(valor: float, valores: list[float]) -> float:
    """Percentil del valor dentro de la zona (0 = el más barato, 100 = el más caro)."""
    if not valores:
        return 50.0
    menores = sum(1 for v in valores if v < valor)
    iguales = sum(1 for v in valores if v == valor)
    return round(100 * (menores + 0.5 * iguales) / len(valores), 1)


def calidad(calificacion: float | None) -> float:
    """Calificación 3.0 → 0 y 5.0 → 100."""
    if calificacion is None:
        return 50.0
    return round(min(100.0, max(0.0, (calificacion - 3) / 2 * 100)), 1)


def cuadrante(x: float, y: float) -> str:
    if y >= 50:
        return "premium" if x >= 50 else "valor"
    return "riesgo" if x >= 50 else "economico"


def calcular_posicion(precio_propio: float | None, competidores: list[Competidor]) -> dict:
    con_precio = [float(c.precio_promedio) for c in competidores if c.precio_promedio is not None]
    puntos = [(_rango(float(c.precio_promedio), con_precio), calidad(c.calificacion))
              for c in competidores if c.precio_promedio is not None]
    calidades = [calidad(c.calificacion) for c in competidores if c.calificacion is not None]
    x = _rango(precio_propio, con_precio) if precio_propio is not None else 50.0
    # Sin reseñas propias, la calidad percibida del negocio se estima en el promedio de la zona
    y = round(mean(calidades), 1) if calidades else 50.0
    return {"x": x, "y": y, "cuadrante": cuadrante(x, y), "es_referencial": len(con_precio) < 3,
            "puntos": puntos, "con_precio": len(con_precio),
            "precio_zona": round(mean(con_precio), 2) if con_precio else None}


# ------------------------------------------------------------------ HU-012 · validación de la respuesta de la IA
class _HallazgoIA(BaseModel):
    model_config = ConfigDict(extra="ignore")
    texto: str = Field(min_length=3, max_length=300)
    evidencia: str = Field(min_length=3, max_length=300)


class _PIA(BaseModel):
    model_config = ConfigDict(extra="ignore")
    puntaje: int = Field(ge=0, le=10)
    hallazgos: list[_HallazgoIA] = Field(min_length=1, max_length=4)

    @field_validator("puntaje", mode="before")
    @classmethod
    def _entero(cls, v):
        if isinstance(v, bool) or not isinstance(v, (int, float)) or int(v) != v:
            raise ValueError("puntaje entero")
        return int(v)


class _DiagnosticoIA(BaseModel):
    model_config = ConfigDict(extra="ignore")
    producto: _PIA
    precio: _PIA
    plaza: _PIA
    promocion: _PIA


class RespuestaInvalida(ValueError):
    pass


def leer_diagnostico(texto: str) -> list[DiagnosticoP]:
    """Acepta el JSON aunque venga envuelto en ```json …```. Lanza RespuestaInvalida si no cumple el esquema."""
    limpio = texto.strip()
    if limpio.startswith("```"):
        limpio = limpio.strip("`")
        limpio = limpio[limpio.find("{"):]
    try:
        d = _DiagnosticoIA.model_validate(json.loads(limpio))
    except (ValueError, ValidationError) as e:
        raise RespuestaInvalida(str(e)[:200]) from e
    return [DiagnosticoP(p, getattr(d, p).puntaje, [Hallazgo(h.texto.strip(), h.evidencia.strip()) for h in getattr(d, p).hallazgos])
            for p in P_ORDEN]
