"""Elige el proveedor de IA según IA_PROVEEDOR (ADR-013). Sin dependencias de BD ni Redis: se prueba solo."""
from app.adapters.fuente_semilla import DatasetSemilla
from app.adapters.ia_fake import FakeAIProvider
from app.adapters.ia_gemini import GeminiProvider
from app.core.config import Config

PROVEEDORES = ("fake", "gemini")


def crear_adaptadores(cfg: Config):
    """Devuelve (fuente de competencia, proveedor de IA). El radar usa siempre el dataset semilla (ADR-014)."""
    fuente = DatasetSemilla(cfg.ia_demora_etapa_s)
    if cfg.ia_proveedor == "fake":
        return fuente, FakeAIProvider(cfg.ia_demora_etapa_s)
    if cfg.ia_proveedor == "gemini":
        clave = cfg.gemini_api_key.get_secret_value() if cfg.gemini_api_key else ""
        return fuente, GeminiProvider(clave, cfg.gemini_modelo)
    raise RuntimeError(f"IA_PROVEEDOR={cfg.ia_proveedor} no es válido: usa {' o '.join(PROVEEDORES)}")
