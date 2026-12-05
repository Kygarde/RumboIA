"""ADR-013: IA_PROVEEDOR elige el proveedor. Las pruebas no llaman a la red ni leen una key real."""
import pytest

from app.adapters.ia_fake import FakeAIProvider
from app.adapters.ia_gemini import GeminiProvider
from app.core.config import Config
from app.core.proveedor_ia import crear_adaptadores


def _cfg(**kw) -> Config:
    return Config(jwt_public_key="x", ia_demora_etapa_s=0, **kw)


def test_fake_por_defecto():
    assert isinstance(crear_adaptadores(_cfg())[1], FakeAIProvider)


def test_gemini_con_key():
    cfg = _cfg(ia_proveedor="gemini", gemini_api_key="clave-de-prueba")
    ia = crear_adaptadores(cfg)[1]
    assert isinstance(ia, GeminiProvider)
    assert ia.modelo == "gemini-3.5-flash-lite"
    assert "clave-de-prueba" not in repr(cfg)
    assert "clave-de-prueba" not in str(cfg.model_dump())


def test_gemini_sin_key_falla_claro():
    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        crear_adaptadores(_cfg(ia_proveedor="gemini"))


def test_proveedor_invalido():
    with pytest.raises(RuntimeError, match="fake o gemini"):
        crear_adaptadores(_cfg(ia_proveedor="vertex"))
