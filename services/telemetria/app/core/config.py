from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

from rumbo_common.seguridad import cargar_pem


class Config(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str = "postgresql+psycopg://telemetria_app:telemetria_app@localhost:5432/rumbo"
    redis_url: str = "redis://localhost:6379/0"
    jwt_public_key: str
    consumidor_nombre: str = "telemetria-1"
    consumidor_en_proceso: bool = False   # ADR-025: True en Render (sin workers gratis)
    log_level: str = "INFO"

    @property
    def clave_publica(self) -> str:
        return cargar_pem(self.jwt_public_key)


@lru_cache
def config() -> Config:
    return Config()
