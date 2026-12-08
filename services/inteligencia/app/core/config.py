from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from rumbo_common.seguridad import cargar_pem


class Config(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://inteligencia_app:inteligencia_app@localhost:5432/rumbo"
    redis_url: str = "redis://localhost:6379/0"
    jwt_public_key: str
    log_level: str = "INFO"
    consumidor_nombre: str = "inteligencia-worker-1"
    consumidor_en_proceso: bool = False   # ADR-025: True en Render (sin workers gratis)
    # fake: FakeAIProvider (pruebas y QA, sin costo). gemini: API de Gemini en AI Studio, nivel gratuito (ADR-013).
    # Radar (ADR-027): semilla = dataset de demostración (ADR-014). maps = Gemini en Vertex AI con Grounding with
    # Google Maps, pagado con el crédito de GCP del equipo; si falla, vuelve solo al dataset semilla.
    ia_proveedor: str = "fake"
    # Llega por la variable de entorno GEMINI_API_KEY. SecretStr evita que aparezca en logs, repr o errores.
    gemini_api_key: SecretStr | None = None
    gemini_modelo: str = "gemini-3.5-flash-lite"
    ia_demora_etapa_s: float = 1.5      # solo el proveedor fake: hace visible el avance por etapas en la pantalla 08
    radar_fuente: str = "semilla"
    gcp_proyecto: str = ""
    gcp_ubicacion: str = "global"
    radar_modelo: str = "gemini-2.5-flash"
    gcp_sa_json: SecretStr | None = None   # llave de la cuenta de servicio (JSON o base64). Nunca en el repo.

    @property
    def clave_publica(self) -> str:
        return cargar_pem(self.jwt_public_key)


@lru_cache
def config() -> Config:
    return Config()
