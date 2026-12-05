"""Tabla de enrutamiento del gateway (contrato: contracts/openapi/gateway-v1.yaml)."""
from __future__ import annotations

import re

PREFIJO = "/api/v1"

# Orden importa: prefijos más específicos primero
RUTAS: list[tuple[str, str]] = [
    ("/admin/usuarios", "identidad"),
    ("/admin/anuncios", "marketplace"),
    ("/admin/metricas", "telemetria"),
    ("/auth", "identidad"),
    ("/cuenta", "identidad"),
    ("/negocio", "negocio"),
    ("/analisis", "inteligencia"),
    ("/planes", "inteligencia"),
    ("/megaprompts", "inteligencia"),
    ("/aliados", "marketplace"),
    ("/aliado", "marketplace"),
    ("/solicitudes", "marketplace"),
    ("/anuncios", "marketplace"),
]

PUBLICAS = {("POST", "/auth/registro"), ("POST", "/auth/login")}
# El megaprompt se arma con plantilla, sin IA (ADR-022): cuenta en A-09 como cualquier ruta
RUTAS_IA = re.compile(r"^/(analisis/[^/]+/(reintentar|ampliar)|planes|planes/[^/]+/(ajustar|regenerar)|negocio/onboarding/completar|negocio/reanalizar)$")
_UUID = re.compile(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}")


def resolver(ruta: str) -> str | None:
    """Devuelve el servicio destino para una ruta SIN el prefijo /api/v1, o None si no existe."""
    for prefijo, servicio in RUTAS:
        if ruta == prefijo or ruta.startswith(prefijo + "/") or ruta.startswith(prefijo + "."):
            return servicio
    return None


def plantilla(ruta: str) -> str:
    """/planes/2b1e.../aprobar -> /planes/{id}/aprobar (los logs nunca guardan IDs reales)."""
    return _UUID.sub("{id}", ruta)[:120]


def es_publica(metodo: str, ruta: str) -> bool:
    return (metodo.upper(), ruta) in PUBLICAS


def es_ruta_ia(ruta: str) -> bool:
    return bool(RUTAS_IA.match(plantilla(ruta).replace("{id}", "x")))


def csrf_valido(metodo: str, cabeceras: dict[str, str]) -> bool:
    """Métodos que modifican datos exigen X-Requested-With (la cookie es SameSite=Lax)."""
    if metodo.upper() in {"GET", "HEAD", "OPTIONS"}:
        return True
    return cabeceras.get("x-requested-with", "").lower() in {"xmlhttprequest", "rumbo-web"}
