"""Worker de telemetría: consume TODOS los streams y guarda eventos y requests (python -m app.consumidor)."""
import redis
from sqlalchemy import create_engine

from app.core.config import config
from app.repositories.sql import insertar
from app.services.ingesta import a_fila
from rumbo_common import logs
from rumbo_common.bus import Consumidor
from rumbo_common.eventos import STREAMS, Evento


def main() -> None:  # pragma: no cover - proceso de larga duración
    cfg = config()
    logs.configurar("svc-telemetria-worker", cfg.log_level)
    motor = create_engine(cfg.database_url, pool_pre_ping=True)

    def guardar(ev: Evento) -> None:
        tabla, fila = a_fila(ev)
        with motor.begin() as c:
            insertar(c, tabla, fila)

    Consumidor(redis.Redis.from_url(cfg.redis_url), grupo="telemetria", nombre=cfg.consumidor_nombre,
               streams=list(STREAMS.values()), manejador=guardar).ejecutar()


if __name__ == "__main__":
    main()
