"""Integración con FastAPI: correlation-id, manejo de errores RFC 9457 y dependencias de auth.
Requiere el extra `rumbo-common[fastapi]`."""
from __future__ import annotations

import logging
import os
import uuid

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .errores import ErrorDominio, problema, validacion
from .logs import correlation_id_ctx
from .seguridad import COOKIE, Identidad, borde_permitido, exigir_rol, verificar

log = logging.getLogger("rumbo.api")
CABECERA_CORRELACION = "X-Correlation-Id"


def instalar(app: FastAPI) -> None:
    secreto = os.environ.get("RUMBO_SECRETO_BORDE", "")

    @app.middleware("http")
    async def correlacion(request: Request, call_next):
        if not borde_permitido(request.url.path, request.headers.get("x-rumbo-borde"), secreto):
            return JSONResponse(problema(ErrorDominio(403, "SRV-BORDE", "Acceso no permitido", "Usa Rumbo desde su página web."), None),
                                status_code=403, media_type="application/problem+json")
        cid = request.headers.get(CABECERA_CORRELACION) or str(uuid.uuid4())
        correlation_id_ctx.set(cid)
        request.state.correlation_id = cid
        resp = await call_next(request)
        resp.headers[CABECERA_CORRELACION] = cid
        return resp

    @app.exception_handler(ErrorDominio)
    async def _dominio(request: Request, exc: ErrorDominio):
        return _respuesta(exc, request)

    @app.exception_handler(RequestValidationError)
    async def _validacion(request: Request, exc: RequestValidationError):
        errores = [{"campo": ".".join(str(p) for p in e["loc"] if p != "body"), "mensaje": _mensaje(e)} for e in exc.errors()]
        return _respuesta(validacion(errores), request)

    @app.exception_handler(Exception)
    async def _inesperado(request: Request, exc: Exception):
        log.exception("error_no_controlado")
        return _respuesta(ErrorDominio(500, "SRV-500", "Error interno", "Ocurrió un problema. Intenta de nuevo."), request)


def _respuesta(exc: ErrorDominio, request: Request) -> JSONResponse:
    return JSONResponse(problema(exc, getattr(request.state, "correlation_id", None)), status_code=exc.status,
                        media_type="application/problem+json")


def _mensaje(e: dict) -> str:
    traducciones = {"missing": "Este dato es obligatorio", "string_too_short": "Es demasiado corto",
                    "value_error": "Valor inválido", "greater_than": "Debe ser mayor", "less_than_equal": "Es demasiado alto",
                    "float_parsing": "Ingresa un número válido", "decimal_parsing": "Ingresa un monto válido en soles"}
    return traducciones.get(e.get("type", ""), e.get("msg", "Valor inválido"))


def dependencia_identidad(clave_publica_pem: str, revocada=None):
    """Devuelve una dependencia FastAPI que valida la cookie JWT.
    `revocada(jti) -> bool` permite consultar revocaciones (solo svc-identidad la usa)."""
    def _dep(request: Request) -> Identidad:
        ident = verificar(request.cookies.get(COOKIE), clave_publica_pem)
        if revocada and revocada(ident.jti):
            from .errores import no_autenticado
            raise no_autenticado("Tu sesión fue cerrada. Inicia sesión de nuevo.", "AUTH-REV")
        return ident
    return _dep


def requiere(dep_identidad, *roles: str):
    def _dep(ident: Identidad = Depends(dep_identidad)) -> Identidad:
        return exigir_rol(ident, *roles)
    return _dep
