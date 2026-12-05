from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

from rumbo_common.seguridad import cargar_pem


class Config(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://identidad_app:identidad_app@localhost:5432/rumbo"
    redis_url: str = "redis://localhost:6379/0"
    jwt_private_key: str
    jwt_public_key: str
    cookie_secure: bool = False          # true en producción (HTTPS)
    seed_password: str = "Rumbo2026!"
    log_level: str = "INFO"

    @property
    def clave_privada(self) -> str:
        return cargar_pem(self.jwt_private_key)

    @property
    def clave_publica(self) -> str:
        return cargar_pem(self.jwt_public_key)


@lru_cache
def config() -> Config:
    return Config()
