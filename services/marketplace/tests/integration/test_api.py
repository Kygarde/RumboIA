"""Pruebas de integración: API real + PostgreSQL real (esquema marketplace migrado).
  DATABASE_URL=... JWT_PUBLIC_KEY=... JWT_PRIVATE_KEY_PRUEBA=... pytest tests/integration
Se omiten si FastAPI, la BD o la llave privada de prueba no están disponibles."""
import os
import uuid
from datetime import date, timedelta

import pytest

pytest.importorskip("fastapi")
if not (os.environ.get("DATABASE_URL") and os.environ.get("JWT_PRIVATE_KEY_PRUEBA")):
    pytest.skip("DATABASE_URL o JWT_PRIVATE_KEY_PRUEBA no configuradas", allow_module_level=True)

from fastapi.testclient import TestClient  # noqa: E402

from app.core import dependencias  # noqa: E402
from app.main import app  # noqa: E402
from rumbo_common.bus import PublicadorMemoria  # noqa: E402
from rumbo_common.eventos import Evento  # noqa: E402
from rumbo_common.seguridad import cargar_pem, emitir  # noqa: E402

pub = PublicadorMemoria()
dependencias._publicador.cache_clear()
dependencias._publicador = lambda: pub
cliente = TestClient(app)
PRIV = cargar_pem(os.environ["JWT_PRIVATE_KEY_PRUEBA"])


def _cookie(rol, uid):
    return {"rumbo_session": emitir(uid, rol, PRIV)[0]}


def _recibir(tipo, data, user_id=None):
    s = dependencias._fabrica()()
    try:
        prod = "identidad" if tipo.startswith("Usuario") else "negocio"
        dependencias.marketplace_de(s).recibir(Evento(type=tipo, producer=prod, correlation_id=uuid.uuid4(), user_id=user_id, data=data))
    finally:
        s.close()


def test_flujo_completo_cotizacion_cierre_anuncio_y_moderacion():
    al_u, em_u, adm_u = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    al, em, adm = _cookie("aliado", al_u), _cookie("emprendedor", em_u), _cookie("admin", adm_u)
    _recibir("UsuarioRegistrado", {"usuario_id": str(al_u), "rol": "aliado", "nombre": "Foto Prueba"})
    _recibir("OnboardingCompletado", {"negocio_id": str(uuid.uuid4()), "analisis_id": str(uuid.uuid4()),
                                      "snapshot": {"nombre": "Dulce Prueba", "distrito": "Los Olivos", "rubro": "reposteria"}}, em_u)

    aliados = cliente.get("/aliados", cookies=em).json()
    mio = next(a for a in aliados if a["nombre_comercial"] == "Foto Prueba")
    assert mio["categoria"] == "otros"

    # HU-020
    r = cliente.post("/solicitudes", cookies=em, json={"aliado_id": mio["id"], "detalle": " "})
    assert r.status_code == 422
    r = cliente.post("/solicitudes", cookies=em, json={"aliado_id": mio["id"], "detalle": "Fotos de 8 tortas",
                                                       "fecha_deseada": str(date.today() + timedelta(days=5)), "presupuesto": 150})
    assert r.status_code == 201 and r.json()["estado"] == "pendiente" and r.json()["cliente"] == "Dulce Prueba"
    sid = r.json()["id"]
    assert [s["id"] for s in cliente.get("/solicitudes", cookies=al).json()] == [sid]

    # HU-021
    otro = _cookie("aliado", uuid.uuid4())
    assert cliente.get(f"/solicitudes/{sid}", cookies=otro).status_code == 404
    r = cliente.post(f"/solicitudes/{sid}/respuesta", cookies=al, json={"precio": 140, "mensaje": "8 fotos editadas"})
    assert r.status_code == 200 and r.json()["respuesta"]["precio"] == 140.0
    assert cliente.post(f"/solicitudes/{sid}/aceptar", cookies=em).json()["estado"] == "aceptada"
    r = cliente.post(f"/solicitudes/{sid}/cerrar", cookies=al, json={"monto": 150})
    assert r.status_code == 200 and r.json()["comision_monto"] == 15.0
    p = cliente.get("/aliado/panel", cookies=al).json()
    assert (p["trabajos_cerrados"], p["comision_mes"]) == (1, 15.0)

    # HU-022, HU-024 y HU-023
    r = cliente.post("/anuncios", cookies=al, json={"titulo": "Fotos de producto", "categoria": "fotografia",
                                                   "distrito": "Los Olivos", "semanas": 2, "presupuesto": 30})
    assert r.status_code == 422
    r = cliente.post("/anuncios", cookies=al, json={"titulo": "Fotos de producto", "categoria": "fotografia",
                                                   "distrito": "Los Olivos", "semanas": 1, "presupuesto": 50})
    assert r.status_code == 201 and r.json()["estado"] == "en_revision"
    aid = r.json()["id"]
    assert cliente.post(f"/admin/anuncios/{aid}/aprobar", cookies=em).status_code == 403
    assert any(x["id"] == aid for x in cliente.get("/admin/anuncios?estado=en_revision", cookies=adm).json())
    assert cliente.post(f"/admin/anuncios/{aid}/rechazar", cookies=adm, json={}).status_code == 422
    assert cliente.post(f"/admin/anuncios/{aid}/aprobar", cookies=adm).json()["estado"] == "activo"
    patro = cliente.get("/anuncios/patrocinados", cookies=em).json()
    assert len(patro) <= 2 and all(x["etiqueta"] == "Patrocinado" for x in patro)
    if any(x["anuncio_id"] == aid for x in patro):
        assert cliente.post(f"/anuncios/{aid}/interacciones", cookies=em, json={"tipo": "clic"}).status_code == 204
    assert cliente.get("/anuncios/mios", cookies=al).json()[0]["id"] == aid

    # HU-024: aliado desactivado
    _recibir("UsuarioEstadoCambiado", {"usuario_id": str(al_u), "rol": "aliado", "estado": "bloqueado"})
    r = cliente.post("/solicitudes", cookies=em, json={"aliado_id": mio["id"], "detalle": "Otra sesión"})
    assert r.status_code == 409 and r.json()["detail"] == "Este aliado no está disponible"
