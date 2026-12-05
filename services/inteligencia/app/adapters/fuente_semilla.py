"""Dataset semilla de competencia (ADR-014, respaldo del grounding con Google Maps).

El escaneo usa este dataset (ADR-014; el grounding con Maps no está en el nivel gratuito): 30 reposterías FICTICIAS
(los nombres no corresponden a negocios reales) que se ubican de forma determinista alrededor del punto
del negocio. Misma entrada → mismo resultado, así el QA es reproducible. Densidad: 1.12 negocios por km²,
calibrada para que un radio de 2 km dé 14 competidores (caso de la HU-010) y uno de 0.5 km dé 0 (HU-009 esc. 2).
La web lo marca como «Datos de demostración»."""
from __future__ import annotations

import hashlib
import math
import random
import time
from decimal import Decimal

from app.services.entidades import Competidor
from app.services.puertos import FuenteNoDisponible
from app.services.reglas import distancia_km

NOMBRES = (
    "Pastelería La Abuela", "Sweet Corner", "Dulce Tentación", "Horno de Mamá", "Tortas Florencia",
    "El Rincón del Postre", "Dulces Valeria", "Repostería Mil Capas", "Tortas y Más Lucía", "Trigo Dorado Pastelería",
    "Cupcake Studio", "Bocaditos Clarita", "Alfajor de Oro", "Merengue & Co.", "Tortería Nube",
    "Casa Cacao Dulces", "Delicias de Pilar", "Postres Mariel", "Horneados Sofía", "La Pastelería del Barrio",
    "Brownie Lab", "Dulce Hogar Tortas", "Pastelería Manjar", "Cheesecake House", "Repostería Arequipeña",
    "Tortas Encanto", "Galletería Luna", "Pastelería Frambuesa", "Kuchen Haus", "Dulcería Canela",
)
DENSIDAD_KM2 = 1.12
MARCA_FALLA = "#falla-fuente"  # solo para QA: hace fallar el primer intento (HU-009 esc. 3)
MARCA_SIN_RESENAS = "#sin-resenas"  # solo para QA: la zona no tiene reseñas publicadas (HU-016 esc. 3)


class DatasetSemilla:
    nombre = "dataset_semilla"
    modelo = "dataset-semilla-v1"

    def __init__(self, demora_s: float = 0.0) -> None:
        self._demora = demora_s

    def buscar(self, lat: float, lng: float, radio_km: float, rubro: str, precio_referencia: float | None,
               contexto: dict) -> list[Competidor]:
        if self._demora:
            time.sleep(self._demora)
        if MARCA_FALLA in (contexto.get("nombre") or "") and contexto.get("intento", 1) == 1:
            raise FuenteNoDisponible("El servicio de búsqueda no respondió")
        semilla = hashlib.sha256(f"{lat:.4f}|{lng:.4f}|{rubro}".encode()).hexdigest()
        rng = random.Random(semilla)
        # Nivel de precios de la zona respecto al negocio: entre 15% más barata y 20% más cara
        base = (precio_referencia or 45.0) * rng.uniform(0.85, 1.20)
        sin_resenas = MARCA_SIN_RESENAS in (contexto.get("nombre") or "")
        out: list[Competidor] = []
        # El k-ésimo competidor cae justo en el borde del círculo donde «caben» k negocios con la densidad dada: así un radio r
        # siempre trae floor(densidad·π·r²) competidores y ampliar el radio conserva a los más cercanos.
        for k in range(1, len(NOMBRES) + 1):
            r_k = math.sqrt(k / (DENSIDAD_KM2 * math.pi))
            d = rng.uniform(0.97 * r_k, r_k)
            ang = rng.uniform(0, 2 * math.pi)
            precio = None if rng.random() < 0.15 else Decimal(str(round(base * rng.lognormvariate(0, 0.22))))
            calif = round(min(5.0, max(3.0, rng.gauss(4.2, 0.35))), 1)
            resenas = rng.randint(6, 420)
            if d > radio_km:
                break
            la = lat + (d / 111.32) * math.cos(ang)
            lo = lng + (d / (111.32 * math.cos(math.radians(lat)))) * math.sin(ang)
            out.append(Competidor(nombre=NOMBRES[(k - 1 + int(semilla[:4], 16)) % len(NOMBRES)], lat=round(la, 6),
                                  lng=round(lo, 6), distancia_km=round(distancia_km((lat, lng), (la, lo)), 2),
                                  precio_promedio=precio, calificacion=None if sin_resenas else calif,
                                  num_resenas=None if sin_resenas else resenas,
                                  fuente_ref="dataset_semilla"))
        return out
