"""Worker de telemetría: consume TODOS los streams y guarda eventos y requests (python -m app.consumidor)."""
from sqlalchemy import create_engine

from app.core.config import config
from app.repositories.sql import insertar
from app.services.ingesta import a_fila
from rumbo_common import logs
from rumbo_common.bus import Consumidor, redis_consumidor
from rumbo_common.eventos import STREAMS, Evento


def crear() -> Consumidor:
    """Lo usa el worker (`python -m app.consumidor`) y el hilo dentro de la API en la nube (ADR-025)."""
    cfg = config()
    motor = create_engine(cfg.database_url, pool_pre_ping=True)

    def guardar(ev: Evento) -> None:
        tabla, fila = a_fila(ev)
        with motor.begin() as c:
            insertar(c, tabla, fila)

    return Consumidor(redis_consumidor(cfg.redis_url), grupo="telemetria", nombre=cfg.consumidor_nombre,
                      streams=list(STREAMS.values()), manejador=guardar)


def main() -> None:  # pragma: no cover - proceso de larga duración
    logs.configurar("svc-telemetria-worker", config().log_level)
    crear().ejecutar()


if __name__ == "__main__":
    main()
