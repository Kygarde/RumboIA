"""JWT RS256 (ADR-016): svc-identidad firma con la clave privada; gateway y servicios verifican con la pública."""
from __future__ import annotations

import base64
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import jwt

from .errores import ErrorDominio, no_autenticado, prohibido

ALGORITMO = "RS256"
EMISOR = "rumbo-identidad"
AUDIENCIA = "rumbo"
DURACION = timedelta(hours=24)  # RNF-06
COOKIE = "rumbo_session"


@dataclass(frozen=True)
class Identidad:
    usuario_id: uuid.UUID
    rol: str
    jti: uuid.UUID


def cargar_pem(valor: str) -> str:
    """Acepta PEM directo o en base64 (más cómodo en variables de entorno)."""
    v = valor.strip()
    if v.startswith("-----BEGIN"):
        return v.replace("\\n", "\n")
    return base64.b64decode(v).decode()


def emitir(usuario_id: uuid.UUID, rol: str, clave_privada_pem: str, ahora: datetime | None = None) -> tuple[str, uuid.UUID, datetime]:
    ahora = ahora or datetime.now(timezone.utc)
    jti = uuid.uuid4()
    exp = ahora + DURACION
    token = jwt.encode(
        {"sub": str(usuario_id), "rol": rol, "jti": str(jti), "iat": ahora, "exp": exp, "iss": EMISOR, "aud": AUDIENCIA},
        clave_privada_pem, algorithm=ALGORITMO,
    )
    return token, jti, exp


def verificar(token: str | None, clave_publica_pem: str) -> Identidad:
    if not token:
        raise no_autenticado()
    try:
        datos = jwt.decode(token, clave_publica_pem, algorithms=[ALGORITMO], audience=AUDIENCIA, issuer=EMISOR,
                           options={"require": ["exp", "sub", "jti", "rol"]})
    except jwt.ExpiredSignatureError as e:
        raise no_autenticado("Tu sesión expiró. Inicia sesión de nuevo.", "AUTH-EXP") from e  # HU-004 esc. 3
    except jwt.PyJWTError as e:
        raise no_autenticado() from e
    return Identidad(uuid.UUID(datos["sub"]), datos["rol"], uuid.UUID(datos["jti"]))


def exigir_rol(identidad: Identidad, *roles: str) -> Identidad:
    if roles and identidad.rol not in roles:
        raise prohibido()
    return identidad


def exigir_dueno(recurso_usuario_id: uuid.UUID | None, identidad: Identidad) -> None:
    """Anti-IDOR (HU-003 esc. 2): si el recurso no es del usuario se responde 404, no 403,
    para no revelar que existe."""
    if recurso_usuario_id is None or recurso_usuario_id != identidad.usuario_id:
        raise ErrorDominio(404, "REC-404", "No encontrado", "El recurso no existe.")
