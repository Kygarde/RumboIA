"""Errores de dominio y su representación RFC 9457 (application/problem+json).

Los servicios lanzan ErrorDominio desde la capa de servicios (sin importar FastAPI).
La capa API los traduce con `problema()` o con el manejador de `rumbo_common.fastapi_ext`.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ErrorDominio(Exception):
    status: int
    codigo: str
    titulo: str
    detalle: str | None = None
    errores: list[dict[str, str]] = field(default_factory=list)

    def __str__(self) -> str:  # pragma: no cover - solo para logs
        return f"{self.codigo}: {self.titulo}"


# Atajos usados en todos los servicios
def no_autenticado(detalle: str = "Inicia sesión para continuar.", codigo: str = "AUTH-401") -> ErrorDominio:
    return ErrorDominio(401, codigo, "No autenticado", detalle)


def prohibido(detalle: str = "Tu rol no tiene permiso para esta acción.") -> ErrorDominio:
    return ErrorDominio(403, "AUTH-403", "Acceso denegado", detalle)


def no_encontrado(detalle: str = "El recurso no existe.") -> ErrorDominio:
    # También se usa cuando el recurso existe pero es de otro usuario (anti-IDOR, HU-003)
    return ErrorDominio(404, "REC-404", "No encontrado", detalle)


def conflicto(codigo: str, detalle: str) -> ErrorDominio:
    return ErrorDominio(409, codigo, "Conflicto", detalle)


def validacion(errores: list[dict[str, str]], detalle: str = "Revisa los datos ingresados.") -> ErrorDominio:
    return ErrorDominio(422, "VAL-422", "Datos inválidos", detalle, errores)


def problema(err: ErrorDominio, correlation_id: str | None = None) -> dict[str, Any]:
    """Cuerpo RFC 9457. Nunca incluye trazas internas (HU-026, RNF-14)."""
    cuerpo: dict[str, Any] = {
        "type": f"https://rumbo.pe/errores/{err.codigo.lower()}",
        "title": err.titulo,
        "status": err.status,
        "codigo": err.codigo,
    }
    if err.detalle:
        cuerpo["detail"] = err.detalle
    if err.errores:
        cuerpo["errores"] = err.errores
    if correlation_id:
        cuerpo["correlation_id"] = correlation_id
    return cuerpo
