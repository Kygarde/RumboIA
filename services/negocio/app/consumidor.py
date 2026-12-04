"""Worker de svc-negocio: consume PlanAprobado (stream de svc-inteligencia) y guarda la meta del plan (python -m app.consumidor).
Idempotente por event_id (tabla negocio.eventos_procesados). Iteración 4A · HU-019."""
import redis

from app.core.config import config
from app.core.dependencias import _fabrica, seguimiento_de
from rumbo_common import logs
from rumbo_common.bus import Consumidor
from rumbo_common.eventos import STREAMS, Evento


def manejar(ev: Evento) -> None:
    if ev.type != "PlanAprobado":
        return
    s = _fabrica()()
    try:
        seguimiento_de(s).recibir_plan_aprobado(ev)
    finally:
        s.close()


def main() -> None:  # pragma: no cover - proceso de larga duración
    cfg = config()
    logs.configurar("svc-negocio-worker", cfg.log_level)
    Consumidor(redis.Redis.from_url(cfg.redis_url), grupo="negocio", nombre=cfg.consumidor_nombre,
               streams=[STREAMS["inteligencia"]], manejador=manejar).ejecutar()


if __name__ == "__main__":
    main()
