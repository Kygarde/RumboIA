from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

from rumbo_common.seguridad import cargar_pem


class Config(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://inteligencia_app:inteligencia_app@localhost:5432/rumbo"
    redis_url: str = "redis://localhost:6379/0"
    jwt_public_key: str
    log_level: str = "INFO"
    consumidor_nombre: str = "inteligencia-worker-1"
    # fake: FakeAIProvider + dataset semilla (sin costo). vertex: Gemini Flash + grounding con Maps (TT-06, pendiente)
    ia_proveedor: str = "fake"
    ia_demora_etapa_s: float = 1.5      # solo el proveedor fake: hace visible el avance por etapas en la pantalla 08

    @property
    def clave_publica(self) -> str:
        return cargar_pem(self.jwt_public_key)


@lru_cache
def config() -> Config:
    return Config()
