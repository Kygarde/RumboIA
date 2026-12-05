from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

from rumbo_common.seguridad import cargar_pem


class Config(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://marketplace_app:marketplace_app@localhost:5432/rumbo"
    redis_url: str = "redis://localhost:6379/0"
    jwt_public_key: str
    log_level: str = "INFO"
    consumidor_nombre: str = "marketplace-worker-1"
    consumidor_en_proceso: bool = False   # ADR-025: True en Render (sin workers gratis)

    @property
    def clave_publica(self) -> str:
        return cargar_pem(self.jwt_public_key)


@lru_cache
def config() -> Config:
    return Config()
