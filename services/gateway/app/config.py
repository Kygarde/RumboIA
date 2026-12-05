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
    limite_registros_por_hora: int = 10     # cuentas creadas por IP (Iteración 6, ajuste de seguridad)
    limite_analisis_por_dia: int = 3        # por usuario: onboarding completado + regenerar análisis
    rumbo_secreto_borde: str = ""           # vacío en local; en la nube lo cargan los .bat de la nube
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
