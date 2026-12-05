"""Worker de svc-negocio (python -m app.consumidor): PlanAprobado (svc-inteligencia) guarda la meta del plan; UsuarioEliminado (svc-identidad) da de baja el negocio.
Idempotente por event_id (tabla negocio.eventos_procesados). Iteraciones 4A (HU-019) y 5 (HU-027)."""

from app.core.config import config
from app.core.dependencias import _fabrica, seguimiento_de
from rumbo_common import logs
from rumbo_common.bus import Consumidor, redis_consumidor
from rumbo_common.eventos import STREAMS, Evento


def manejar(ev: Evento) -> None:
    if ev.type not in ("PlanAprobado", "UsuarioEliminado"):
        return
    s = _fabrica()()
    try:
        svc = seguimiento_de(s)
        if ev.type == "PlanAprobado":
            svc.recibir_plan_aprobado(ev)
        else:
            svc.recibir_usuario_eliminado(ev)   # HU-027: borrado lógico del negocio
    finally:
        s.close()


def crear() -> Consumidor:
    """Lo usa el worker (`python -m app.consumidor`) y el hilo dentro de la API en la nube (ADR-025)."""
    cfg = config()
    return Consumidor(redis_consumidor(cfg.redis_url), grupo="negocio", nombre=cfg.consumidor_nombre,
                      streams=[STREAMS["inteligencia"], STREAMS["identidad"]], manejador=manejar)


def main() -> None:  # pragma: no cover - proceso de larga duración
    logs.configurar("svc-negocio-worker", config().log_level)
    crear().ejecutar()


if __name__ == "__main__":
    main()
