from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

from rumbo_common.seguridad import cargar_pem


class Config(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    jwt_public_key: str
    redis_url: str = "redis://localhost:6379/0"
    identidad_url: str = "http://localhost:8001"
    negocio_url: str = "http://localhost:8002"
    inteligencia_url: str = "http://localhost:8003"
    marketplace_url: str = "http://localhost:8004"
    telemetria_url: str = "http://localhost:8006"
    rate_limit_por_minuto: int = 60
    cors_origenes: str = "http://localhost:3000"
    log_level: str = "INFO"

    @property
    def clave_publica(self) -> str:
        return cargar_pem(self.jwt_public_key)

    def url(self, servicio: str) -> str:
        return getattr(self, f"{servicio}_url")


@lru_cache
def config() -> Config:
    return Config()
