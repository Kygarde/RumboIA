"""Worker de svc-marketplace (python -m app.consumidor). Iteración 4B.
Consume de svc-identidad: UsuarioRegistrado (perfil inicial del aliado), UsuarioEstadoCambiado (HU-024: aliado activo o no)
y UsuarioEliminado; de svc-negocio: OnboardingCompletado (nombre y distrito del negocio para cotizaciones y anuncios).
Idempotente por event_id (tabla marketplace.eventos_procesados)."""
import redis

from app.core.config import config
from app.core.dependencias import _fabrica, marketplace_de
from rumbo_common import logs
from rumbo_common.bus import Consumidor
from rumbo_common.eventos import STREAMS, Evento


def manejar(ev: Evento) -> None:
    s = _fabrica()()
    try:
        marketplace_de(s).recibir(ev)
    finally:
        s.close()


def main() -> None:  # pragma: no cover - proceso de larga duración
    cfg = config()
    logs.configurar("svc-marketplace-worker", cfg.log_level)
    Consumidor(redis.Redis.from_url(cfg.redis_url), grupo="marketplace", nombre=cfg.consumidor_nombre,
               streams=[STREAMS["identidad"], STREAMS["negocio"]], manejador=manejar).ejecutar()


if __name__ == "__main__":
    main()
