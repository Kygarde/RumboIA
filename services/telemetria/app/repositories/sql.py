from __future__ import annotations

from datetime import datetime

from sqlalchemy import text
from sqlalchemy.engine import Connection

from app.services.metricas import FilaEvento, FilaRequest

INSERT_EVENTO = text("""
INSERT INTO telemetria.eventos (event_id, tipo, productor, usuario_id, rol, correlation_id, payload, duracion_ms, ocurrido_at)
VALUES (:event_id, :tipo, :productor, :usuario_id, :rol, :correlation_id, CAST(:payload AS jsonb), :duracion_ms, :ocurrido_at)
ON CONFLICT (event_id) DO NOTHING""")  # idempotencia por event_id

INSERT_REQUEST = text("""
INSERT INTO telemetria.requests_log (servicio, metodo, ruta_plantilla, status, duracion_ms, es_ruta_ia, correlation_id, created_at)
VALUES (:servicio, :metodo, :ruta_plantilla, :status, :duracion_ms, :es_ruta_ia, :correlation_id, :created_at)""")


def insertar(c: Connection, tabla: str, fila: dict) -> None:
    import json
    if tabla == "eventos":
        c.execute(INSERT_EVENTO, {**fila, "payload": json.dumps(fila["payload"], default=str)})
    else:
        c.execute(INSERT_REQUEST, fila)


def leer(c: Connection, desde: datetime, hasta: datetime) -> tuple[list[FilaEvento], list[FilaRequest]]:
    ev = c.execute(text("""SELECT tipo, usuario_id::text, ocurrido_at, payload FROM telemetria.eventos
                           WHERE ocurrido_at >= :d AND ocurrido_at < :h"""), {"d": desde, "h": hasta}).all()
    rq = c.execute(text("""SELECT status, duracion_ms, es_ruta_ia FROM telemetria.requests_log
                           WHERE created_at >= :d AND created_at < :h"""), {"d": desde, "h": hasta}).all()
    return [FilaEvento(*r) for r in ev], [FilaRequest(*r) for r in rq]
