"""Pruebas de integración: API real + PostgreSQL real (esquema negocio migrado).
  DATABASE_URL=... JWT_PUBLIC_KEY=... JWT_PRIVATE_KEY_PRUEBA=... pytest tests/integration
Se omiten si FastAPI, la BD o la llave privada de prueba no están disponibles."""
import os
import uuid

import pytest

pytest.importorskip("fastapi")
if not (os.environ.get("DATABASE_URL") and os.environ.get("JWT_PRIVATE_KEY_PRUEBA")):
    pytest.skip("DATABASE_URL o JWT_PRIVATE_KEY_PRUEBA no configuradas", allow_module_level=True)

from fastapi.testclient import TestClient  # noqa: E402

from app.core import dependencias  # noqa: E402
from app.main import app  # noqa: E402
from rumbo_common.bus import PublicadorMemoria  # noqa: E402
from rumbo_common.seguridad import cargar_pem, emitir  # noqa: E402

pub = PublicadorMemoria()
dependencias._publicador.cache_clear()
dependencias._publicador = lambda: pub
cliente = TestClient(app)
PRIV = cargar_pem(os.environ["JWT_PRIVATE_KEY_PRUEBA"])


def _cookie(rol="emprendedor"):
    return {"rumbo_session": emitir(uuid.uuid4(), rol, PRIV)[0]}


def test_onboarding_completo_e_idor():
    a, b = _cookie(), _cookie()
    assert cliente.get("/negocio", cookies=a).json()["onboarding_paso"] == 0
    r = cliente.put("/negocio", cookies=a, json={"nombre": "Dulce Mía", "distrito": "Los Olivos",
                                                 "antiguedad": "menos_1_anio", "canales": ["instagram"]})
    assert r.status_code == 200 and r.json()["canales"] == ["instagram"]
    p = cliente.post("/negocio/productos", cookies=a, json={"nombre": "Torta", "costo": 38, "precio": 65}).json()
    assert p["margen_pct"] == 41.54
    assert cliente.put(f"/negocio/productos/{p['id']}", cookies=b, json={"nombre": "x", "costo": 1, "precio": 2}).status_code == 404
    r = cliente.put("/negocio/finanzas", cookies=a, json={"capital": 300, "presupuesto_mensual": 500, "objetivo": "primeras_ventas"})
    assert r.status_code == 422
    assert cliente.put("/negocio/finanzas", cookies=a, json={"capital": 1500, "presupuesto_mensual": 300,
                                                             "objetivo": "primeras_ventas"}).status_code == 200
    assert cliente.put("/negocio/zona", cookies=a, json={"lat": -11.99, "lng": -77.07, "radio_km": 2}).status_code == 200
    assert cliente.post("/negocio/onboarding/completar", cookies=a).status_code == 202
    assert cliente.get("/negocio", cookies=a).json()["onboarding_completado"] is True


def test_rol_aliado_no_entra():
    assert cliente.get("/negocio", cookies=_cookie("aliado")).status_code == 403
