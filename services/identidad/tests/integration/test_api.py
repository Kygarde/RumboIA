"""Pruebas de integración: API real + PostgreSQL real.
Requieren las dependencias del servicio y una BD migrada:
  DATABASE_URL=... JWT_PRIVATE_KEY=... JWT_PUBLIC_KEY=... pytest tests/integration
Se omiten automáticamente si FastAPI o la BD no están disponibles."""
import os
import uuid

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("sqlalchemy")
if not os.environ.get("DATABASE_URL"):
    pytest.skip("DATABASE_URL no configurada", allow_module_level=True)

from fastapi.testclient import TestClient  # noqa: E402

from app.core import dependencias  # noqa: E402
from app.main import app  # noqa: E402
from rumbo_common.bus import PublicadorMemoria  # noqa: E402

pub = PublicadorMemoria()
dependencias._publicador.cache_clear()
dependencias._publicador = lambda: pub  # sin Redis en las pruebas
cliente = TestClient(app)


def _email():
    return f"qa-{uuid.uuid4().hex[:8]}@rumbo.pe"


def test_flujo_registro_login_me_logout():
    email = _email()
    r = cliente.post("/auth/registro", json={"nombre": "QA", "email": email, "password": "clave1234",
                                             "rol": "emprendedor", "acepta_terminos": True})
    assert r.status_code == 201 and r.json()["rol"] == "emprendedor"
    assert cliente.post("/auth/registro", json={"nombre": "QA", "email": email.upper(), "password": "clave1234",
                                                "rol": "aliado", "acepta_terminos": True}).status_code == 409
    r = cliente.post("/auth/login", json={"email": email, "password": "clave1234"})
    assert r.status_code == 200 and "rumbo_session" in r.cookies
    assert r.headers["set-cookie"].lower().count("httponly") == 1
    cookie = r.cookies["rumbo_session"]
    assert cliente.get("/auth/me", cookies={"rumbo_session": cookie}).status_code == 200
    assert cliente.post("/auth/logout", cookies={"rumbo_session": cookie}).status_code == 204
    r = cliente.get("/auth/me", cookies={"rumbo_session": cookie})
    assert r.status_code == 401 and r.headers["content-type"].startswith("application/problem+json")


def test_password_debil_devuelve_422_con_reglas():
    r = cliente.post("/auth/registro", json={"nombre": "QA", "email": _email(), "password": "abc",
                                             "rol": "emprendedor", "acepta_terminos": True})
    assert r.status_code == 422
    assert {"campo": "password", "mensaje": "Al menos un número"} in r.json()["errores"]


def test_bloqueo_tras_5_fallos():
    email = _email()
    cliente.post("/auth/registro", json={"nombre": "QA", "email": email, "password": "clave1234",
                                         "rol": "emprendedor", "acepta_terminos": True})
    for _ in range(5):
        assert cliente.post("/auth/login", json={"email": email, "password": "mala12345"}).status_code == 401
    assert cliente.post("/auth/login", json={"email": email, "password": "clave1234"}).status_code == 423
