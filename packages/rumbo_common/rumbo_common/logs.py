"""Logs JSON estructurados sin datos personales (RNF-09)."""
from __future__ import annotations

import json
import logging
import sys
from contextvars import ContextVar

correlation_id_ctx: ContextVar[str | None] = ContextVar("correlation_id", default=None)
_CAMPOS_ESTANDAR = set(vars(logging.makeLogRecord({})).keys()) | {"message", "asctime"}


class FormatoJSON(logging.Formatter):
    def __init__(self, servicio: str) -> None:
        super().__init__()
        self.servicio = servicio

    def format(self, r: logging.LogRecord) -> str:
        base = {"nivel": r.levelname, "servicio": self.servicio, "evento": r.getMessage(),
                "logger": r.name, "correlation_id": correlation_id_ctx.get()}
        base.update({k: v for k, v in vars(r).items() if k not in _CAMPOS_ESTANDAR})
        if r.exc_info:
            base["excepcion"] = self.formatException(r.exc_info)
        return json.dumps(base, default=str, ensure_ascii=False)


def configurar(servicio: str, nivel: str = "INFO") -> None:
    h = logging.StreamHandler(sys.stdout)
    h.setFormatter(FormatoJSON(servicio))
    raiz = logging.getLogger()
    raiz.handlers = [h]
    raiz.setLevel(nivel)
