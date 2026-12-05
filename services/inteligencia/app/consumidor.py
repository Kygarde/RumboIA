"""Worker de svc-inteligencia: consume OnboardingCompletado, corre el análisis y genera el plan inicial (python -m app.consumidor).
Escucha svc-negocio y, desde la Iteración 5, UsuarioEliminado de svc-identidad (HU-027). Idempotente por event_id (tabla inteligencia.eventos_procesados)."""

from app.core.config import config
from app.core.dependencias import _fabrica, analizar_y_planificar, servicio
from rumbo_common import logs
from rumbo_common.bus import Consumidor, redis_consumidor
from rumbo_common.eventos import STREAMS, Evento


def manejar(ev: Evento) -> None:
    if ev.type == "UsuarioEliminado":   # HU-027: borrar los datos derivados de la cuenta
        s = _fabrica()()
        try:
            servicio(s).recibir_usuario_eliminado(ev)
        finally:
            s.close()
        return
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


def crear() -> Consumidor:
    """Lo usa el worker (`python -m app.consumidor`) y el hilo dentro de la API en la nube (ADR-025)."""
    cfg = config()
    return Consumidor(redis_consumidor(cfg.redis_url), grupo="inteligencia", nombre=cfg.consumidor_nombre,
                      streams=[STREAMS["negocio"], STREAMS["identidad"]], manejador=manejar)


def main() -> None:  # pragma: no cover - proceso de larga duración
    logs.configurar("svc-inteligencia-worker", config().log_level)
    crear().ejecutar()


if __name__ == "__main__":
    main()
