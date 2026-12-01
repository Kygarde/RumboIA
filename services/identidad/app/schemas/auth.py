"""DTO de entrada y salida = contrato OpenAPI (contracts/openapi/gateway-v1.yaml)."""
import uuid
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegistroIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nombre: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(max_length=72)          # las reglas de fuerza las valida el dominio con mensajes claros
    rol: Literal["emprendedor", "aliado"]
    acepta_terminos: bool


class LoginIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr
    password: str = Field(max_length=72)


class CuentaIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nombre: str = Field(min_length=2, max_length=120)


class EliminarCuentaIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    confirmacion_email: EmailStr


class UsuarioOut(BaseModel):
    id: uuid.UUID
    nombre: str
    email: EmailStr
    rol: Literal["emprendedor", "aliado", "admin"]
