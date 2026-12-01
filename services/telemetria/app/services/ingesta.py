"""Traduce un Evento del bus a una fila de telemetría (sin datos personales)."""
from __future__ import annotations

from rumbo_common.eventos import Evento


def a_fila(ev: Evento) -> tuple[str, dict]:
    """Devuelve (tabla, valores). RequestCompletado va a requests_log; el resto a eventos."""
    if ev.type == "RequestCompletado":
        d = ev.data
        return "requests_log", {"servicio": d["servicio"], "metodo": d["metodo"], "ruta_plantilla": d["ruta_plantilla"],
                                "status": d["status"], "duracion_ms": d["duracion_ms"], "es_ruta_ia": d["es_ruta_ia"],
                                "correlation_id": ev.correlation_id, "created_at": ev.occurred_at}
    rol = ev.data.get("rol")
    return "eventos", {"event_id": ev.event_id, "tipo": ev.type, "productor": ev.producer, "usuario_id": ev.user_id,
                       "rol": rol, "correlation_id": ev.correlation_id, "payload": ev.data,
                       "duracion_ms": ev.data.get("duracion_ms"), "ocurrido_at": ev.occurred_at}
