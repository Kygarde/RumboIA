"""Worker de svc-negocio (python -m app.consumidor): PlanAprobado (svc-inteligencia) guarda la meta del plan; UsuarioEliminado (svc-identidad) da de baja el negocio.
Idempotente por event_id (tabla negocio.eventos_procesados). Iteraciones 4A (HU-019) y 5 (HU-027)."""
import redis

from app.core.config import config
from app.core.dependencias import _fabrica, seguimiento_de
from rumbo_common import logs
from rumbo_common.bus import Consumidor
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


def main() -> None:  # pragma: no cover - proceso de larga duración
    cfg = config()
    logs.configurar("svc-negocio-worker", cfg.log_level)
    Consumidor(redis.Redis.from_url(cfg.redis_url), grupo="negocio", nombre=cfg.consumidor_nombre,
               streams=[STREAMS["inteligencia"], STREAMS["identidad"]], manejador=manejar).ejecutar()


if __name__ == "__main__":
    main()
