"""Sobre (envelope) común de eventos. Contrato: contracts/eventos/catalogo.md."""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

Productor = Literal["gateway", "identidad", "negocio", "inteligencia", "marketplace"]

# Un stream por servicio productor
STREAMS: dict[str, str] = {
    "gateway": "rumbo.gateway",
    "identidad": "rumbo.identidad",
    "negocio": "rumbo.negocio",
    "inteligencia": "rumbo.inteligencia",
    "marketplace": "rumbo.marketplace",
}
STREAM_DLQ = "rumbo.dlq"

# Campos prohibidos en cualquier evento (RNF-09, Ley 29733)
CAMPOS_PROHIBIDOS = {"email", "password", "password_hash", "telefono", "direccion"}


class Evento(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: uuid.UUID = Field(default_factory=uuid.uuid4)
    type: str
    version: Literal[1] = 1
    occurred_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    producer: Productor
    correlation_id: uuid.UUID
    user_id: uuid.UUID | None = None
    data: dict[str, Any]

    def model_post_init(self, __context: Any) -> None:
        prohibidos = CAMPOS_PROHIBIDOS & set(_claves(self.data))
        if prohibidos:
            raise ValueError(f"El evento {self.type} lleva datos personales prohibidos: {sorted(prohibidos)}")

    @property
    def stream(self) -> str:
        return STREAMS[self.producer]

    def a_redis(self) -> dict[str, str]:
        """Redis Streams guarda pares campo/valor planos: se serializa el sobre completo."""
        return {"evento": self.model_dump_json()}

    @classmethod
    def desde_redis(cls, campos: dict[str | bytes, str | bytes]) -> "Evento":
        crudo = campos.get("evento") or campos.get(b"evento")
        if isinstance(crudo, bytes):
            crudo = crudo.decode()
        return cls.model_validate(json.loads(crudo))


def _claves(d: Any) -> list[str]:
    if isinstance(d, dict):
        out = list(d.keys())
        for v in d.values():
            out += _claves(v)
        return out
    if isinstance(d, list):
        return [k for x in d for k in _claves(x)]
    return []
