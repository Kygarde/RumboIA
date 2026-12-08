"""Elige el proveedor de IA según IA_PROVEEDOR (ADR-013). Sin dependencias de BD ni Redis: se prueba solo."""
from app.adapters.fuente_maps import FuenteConRespaldo, FuenteMapsGrounding
from app.adapters.fuente_semilla import DatasetSemilla
from app.adapters.ia_fake import FakeAIProvider
from app.adapters.ia_gemini import GeminiProvider
from app.core.config import Config

PROVEEDORES = ("fake", "gemini")
FUENTES = ("semilla", "maps")


def crear_adaptadores(cfg: Config):
    """Devuelve (fuente de competencia, proveedor de IA)."""
    fuente = crear_fuente(cfg)
    if cfg.ia_proveedor == "fake":
        return fuente, FakeAIProvider(cfg.ia_demora_etapa_s)
    if cfg.ia_proveedor == "gemini":
        clave = cfg.gemini_api_key.get_secret_value() if cfg.gemini_api_key else ""
        return fuente, GeminiProvider(clave, cfg.gemini_modelo)
    raise RuntimeError(f"IA_PROVEEDOR={cfg.ia_proveedor} no es válido: usa {' o '.join(PROVEEDORES)}")


def crear_fuente(cfg: Config):
    """semilla: dataset de demostración (ADR-014). maps: Google Maps vía Vertex con respaldo en el dataset (ADR-027)."""
    semilla = DatasetSemilla(cfg.ia_demora_etapa_s)
    if cfg.radar_fuente == "semilla":
        return semilla
    if cfg.radar_fuente == "maps":
        llave = cfg.gcp_sa_json.get_secret_value() if cfg.gcp_sa_json else ""
        maps = FuenteMapsGrounding(llave, cfg.gcp_proyecto, cfg.gcp_ubicacion, cfg.radar_modelo)
        return FuenteConRespaldo(maps, semilla)
    raise RuntimeError(f"RADAR_FUENTE={cfg.radar_fuente} no es válido: usa {' o '.join(FUENTES)}")
