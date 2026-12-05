"""Entidades del dominio de identidad (sin dependencias de framework ni de BD)."""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime

ROLES_REGISTRABLES = ("emprendedor", "aliado")  # el admin solo se crea por seed


@dataclass
class Usuario:
    email: str
    password_hash: str
    nombre: str
    rol: str
    acepto_terminos_at: datetime
    id: uuid.UUID = field(default_factory=uuid.uuid4)
    estado: str = "activo"          # activo | bloqueado | eliminado
    bloqueado_hasta: datetime | None = None
    deleted_at: datetime | None = None

    @property
    def vivo(self) -> bool:
        return self.deleted_at is None and self.estado != "eliminado"


@dataclass
class Sesion:
    usuario_id: uuid.UUID
    jti: uuid.UUID
    expira_at: datetime
    ip: str | None = None
    user_agent: str | None = None
    revocada_at: datetime | None = None
