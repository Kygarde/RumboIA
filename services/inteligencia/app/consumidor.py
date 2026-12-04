"""Worker de svc-inteligencia: consume OnboardingCompletado, corre el análisis y genera el plan inicial (python -m app.consumidor).
Escucha solo el stream de svc-negocio. Idempotente por event_id (tabla inteligencia.eventos_procesados)."""
import redis

from app.core.config import config
from app.core.dependencias import _fabrica, analizar_y_planificar, servicio
from rumbo_common import logs
from rumbo_common.bus import Consumidor
from rumbo_common.eventos import STREAMS, Evento


def manejar(ev: Evento) -> None:
    if ev.type != "OnboardingCompletado":
        return
    s = _fabrica()()
    try:
        svc = servicio(s)
        analisis_id = svc.recibir_onboarding(ev)
        if analisis_id is not None:
            analizar_y_planificar(s, analisis_id, ev.correlation_id)   # 4 etapas + plan inicial (HU-013)
    finally:
        s.close()


def main() -> None:  # pragma: no cover - proceso de larga duración
    cfg = config()
    logs.configurar("svc-inteligencia-worker", cfg.log_level)
    Consumidor(redis.Redis.from_url(cfg.redis_url), grupo="inteligencia", nombre=cfg.consumidor_nombre,
               streams=[STREAMS["negocio"]], manejador=manejar).ejecutar()


if __name__ == "__main__":
    main()
