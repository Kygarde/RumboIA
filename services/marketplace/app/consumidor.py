"""Worker de svc-marketplace (python -m app.consumidor). Iteración 4B.
Consume de svc-identidad: UsuarioRegistrado (perfil inicial del aliado), UsuarioEstadoCambiado (HU-024: aliado activo o no)
y UsuarioEliminado; de svc-negocio: OnboardingCompletado (nombre y distrito del negocio para cotizaciones y anuncios).
Idempotente por event_id (tabla marketplace.eventos_procesados)."""

from app.core.config import config
from app.core.dependencias import _fabrica, marketplace_de
from rumbo_common import logs
from rumbo_common.bus import Consumidor, redis_consumidor
from rumbo_common.eventos import STREAMS, Evento


def manejar(ev: Evento) -> None:
    s = _fabrica()()
    try:
        marketplace_de(s).recibir(ev)
    finally:
        s.close()


def crear() -> Consumidor:
    """Lo usa el worker (`python -m app.consumidor`) y el hilo dentro de la API en la nube (ADR-025)."""
    cfg = config()
    return Consumidor(redis_consumidor(cfg.redis_url), grupo="marketplace", nombre=cfg.consumidor_nombre,
                      streams=[STREAMS["identidad"], STREAMS["negocio"]], manejador=manejar)


def main() -> None:  # pragma: no cover - proceso de larga duración
    logs.configurar("svc-marketplace-worker", config().log_level)
    crear().ejecutar()


if __name__ == "__main__":
    main()
