"""QA automático de la Iteración 3A (Onboarding · HU-005 a HU-008) contra el entorno de docker compose.
Solo librería estándar. Uso:  python scripts/qa_iteracion_3a.py  [--gateway http://localhost:8000]
Imprime PASA/FALLA por cada caso QA. No reemplaza la prueba visual del checklist (docs/qa/QA_ITERACION_3A.md)."""
from __future__ import annotations

import argparse
import os
import sys
import time
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa_iteracion_2 import SEED_PASSWORD, Cliente  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

resultados: list[tuple[str, bool, str]] = []
PERFIL = {"nombre": "Dulce Mía Repostería", "distrito": "Los Olivos", "antiguedad": "menos_1_anio",
          "canales": ["instagram", "whatsapp"]}


def caso(cid: str, ok: bool, detalle: str = "") -> None:
    resultados.append((cid, ok, detalle))
    print(f"{'PASA ' if ok else 'FALLA'}  {cid:10s} {detalle}")


def _errores(b) -> dict[str, str]:
    return {e["campo"]: e["mensaje"] for e in b.get("errores", [])} if isinstance(b, dict) else {}


def emprendedor(base: str, nombre: str) -> Cliente:
    c = Cliente(base)
    email = f"qa3a-{uuid.uuid4().hex[:8]}@rumbo.pe"
    c.pedir("POST", "/auth/registro", {"nombre": nombre, "email": email, "password": "clave1234",
                                       "rol": "emprendedor", "acepta_terminos": True})
    c.pedir("POST", "/auth/login", {"email": email, "password": "clave1234"})
    c.email = email  # type: ignore[attr-defined]
    return c


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gateway", default="http://localhost:8000")
    base = ap.parse_args().gateway
    a = emprendedor(base, "Ana Onboarding")

    s, b, _ = a.pedir("GET", "/negocio")
    caso("QA-005-0", s == 200 and b.get("onboarding_paso") == 0, f"negocio nuevo en paso {b.get('onboarding_paso') if isinstance(b, dict) else s}")

    # HU-005
    s, b, _ = a.pedir("PUT", "/negocio", {**PERFIL, "nombre": " ", "distrito": ""})
    e = _errores(b)
    caso("QA-005-2", s == 422 and e.get("nombre") == e.get("distrito") == "Este dato es obligatorio", f"status {s}, {e}")
    s, b, _ = a.pedir("PUT", "/negocio", PERFIL)
    caso("QA-005-1", s == 200 and b.get("onboarding_paso") == 1 and b.get("canales") == ["instagram", "whatsapp"], f"status {s}")
    # "Retomar": otra sesión (otro navegador) del mismo usuario ve los mismos datos
    a2 = Cliente(base)
    a2.pedir("POST", "/auth/login", {"email": a.email, "password": "clave1234"})  # type: ignore[attr-defined]
    s, b, _ = a2.pedir("GET", "/negocio")
    caso("QA-005-3", s == 200 and b.get("nombre") == PERFIL["nombre"] and b.get("onboarding_paso") == 1,
         "nueva sesión recupera el paso 1 con sus datos")

    # HU-006
    s, b, _ = a.pedir("PUT", "/negocio/finanzas", {"capital": 1500, "presupuesto_mensual": 300, "objetivo": "primeras_ventas"})
    caso("QA-006-3", s == 409, f"sin productos no avanza al paso 3 = {s}")
    s, torta, _ = a.pedir("POST", "/negocio/productos", {"nombre": "Torta de chocolate", "costo": 38, "precio": 65})
    caso("QA-006-1", s == 201 and round(torta.get("margen_pct", 0)) == 42 and torta.get("a_perdida") is False,
         f"margen {torta.get('margen_pct') if isinstance(torta, dict) else s}%")
    s, b, _ = a.pedir("POST", "/negocio/productos", {"nombre": "Alfajor", "costo": 20, "precio": 15})
    caso("QA-006-2", s == 201 and b.get("a_perdida") is True and b.get("margen_pct", 0) < 0, f"margen {b.get('margen_pct')}%")
    if s == 201:
        a.pedir("DELETE", f"/negocio/productos/{b['id']}")

    # QA-003-2 · IDOR: otro emprendedor no puede leer, editar ni borrar el producto de A
    intruso = emprendedor(base, "Intruso QA")
    intruso.pedir("PUT", "/negocio", {**PERFIL, "nombre": "Otro negocio"})
    pid = torta.get("id") if isinstance(torta, dict) else str(uuid.uuid4())
    s_put, _, _ = intruso.pedir("PUT", f"/negocio/productos/{pid}", {"nombre": "Hackeado", "costo": 1, "precio": 2})
    s_del, _, _ = intruso.pedir("DELETE", f"/negocio/productos/{pid}")
    s_inex, _, _ = intruso.pedir("PUT", f"/negocio/productos/{uuid.uuid4()}", {"nombre": "x", "costo": 1, "precio": 2})
    _, lista_intruso, _ = intruso.pedir("GET", "/negocio/productos")
    _, lista_a, _ = a.pedir("GET", "/negocio/productos")
    intacto = isinstance(lista_a, list) and [p["nombre"] for p in lista_a] == ["Torta de chocolate"]
    caso("QA-003-2", s_put == s_del == s_inex == 404 and lista_intruso == [] and intacto,
         f"editar={s_put}, borrar={s_del}, id inexistente={s_inex} (mismo 404), producto de A intacto={intacto}")
    aliado = Cliente(base)
    aliado.pedir("POST", "/auth/login", {"email": "aliado@rumbo.pe", "password": SEED_PASSWORD})
    s, _, _ = aliado.pedir("GET", "/negocio")
    caso("QA-003-3b", s == 403, f"aliado -> /negocio = {s}")

    # HU-007
    s, b, _ = a.pedir("PUT", "/negocio/finanzas", {"capital": 300, "presupuesto_mensual": 500, "objetivo": "primeras_ventas"})
    caso("QA-007-2", s == 422 and _errores(b).get("presupuesto_mensual") == "El presupuesto no puede superar tu capital", f"status {s}")
    s, b, _ = a.pedir("PUT", "/negocio/finanzas", {"capital": "-10", "presupuesto_mensual": "abc", "objetivo": "primeras_ventas"})
    e = _errores(b)
    caso("QA-007-3", s == 422 and e.get("capital") == e.get("presupuesto_mensual") == "Ingresa un monto válido en soles", f"status {s}")
    s, b, _ = a.pedir("PUT", "/negocio/finanzas", {"capital": 1500, "presupuesto_mensual": 300, "objetivo": "primeras_ventas"})
    caso("QA-007-1", s == 200 and b.get("capital") == 1500, f"status {s}")

    # HU-008
    s, b, _ = a.pedir("PUT", "/negocio/zona", {"lat": -11.99, "lng": -77.07, "radio_km": 12})
    caso("QA-008-2", s == 422 and "radio_km" in _errores(b), f"radio 12 km = {s}")
    s, b, _ = a.pedir("PUT", "/negocio/zona", {"radio_km": 2, "distrito_respaldo": "Los Olivos"})
    caso("QA-008-3", s == 200 and b.get("lat") is None and b.get("distrito_respaldo") == "Los Olivos", "sin mapa: usa el distrito")
    s, b, _ = a.pedir("PUT", "/negocio/zona", {"lat": -11.99, "lng": -77.07, "radio_km": 2})
    s2, b2, _ = a.pedir("POST", "/negocio/onboarding/completar")
    caso("QA-008-1", s == 200 and s2 == 202 and "analisis_id" in b2, f"zona={s}, completar={s2}")
    s3, b3, _ = a.pedir("POST", "/negocio/onboarding/completar")
    caso("QA-008-x", s3 == 409, f"completar dos veces = {s3}")

    # A-01 llega a telemetría por el bus (OnboardingCompletado)
    admin = Cliente(base)
    admin.pedir("POST", "/auth/login", {"email": "admin@rumbo.pe", "password": SEED_PASSWORD})
    time.sleep(3)
    s, b, _ = admin.pedir("GET", "/admin/metricas")
    onb = next((x["usuarios"] for x in b.get("embudo", []) if x["paso"] == "Onboarding completo"), 0) if isinstance(b, dict) else 0
    a01 = next((k.get("valor") for k in b.get("kpis", []) if k["id"] == "A-01"), None) if isinstance(b, dict) else None
    caso("A-01", s == 200 and onb >= 1, f"embudo Onboarding completo={onb}, A-01={a01}%")

    fallas = [r for r in resultados if not r[1]]
    print(f"\n{len(resultados) - len(fallas)}/{len(resultados)} casos pasan")
    raise SystemExit(1 if fallas else 0)


if __name__ == "__main__":
    main()
