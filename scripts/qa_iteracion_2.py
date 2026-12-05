"""QA automático de la Iteración 2 contra el entorno levantado con docker compose.
Solo librería estándar. Uso:  python scripts/qa_iteracion_2.py  [--gateway http://localhost:8000]
Imprime PASA/FALLA por cada caso QA. No reemplaza la prueba visual del checklist (docs/qa/QA_ITERACION_2.md)."""
from __future__ import annotations

import argparse
import http.cookiejar
import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid

# La consola de Windows (cp1252) no imprime algunos caracteres: se fuerza UTF-8
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SEED_PASSWORD = os.environ.get("SEED_PASSWORD", "Rumbo2026!")
resultados: list[tuple[str, bool, str]] = []


class Cliente:
    def __init__(self, base: str) -> None:
        self.base = base.rstrip("/") + "/api/v1"
        self.jar = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))

    def pedir(self, metodo: str, ruta: str, cuerpo: dict | None = None, csrf: bool = True) -> tuple[int, dict | str, dict]:
        datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
        req = urllib.request.Request(self.base + ruta, data=datos, method=metodo)
        if datos:
            req.add_header("Content-Type", "application/json")
        if csrf:
            req.add_header("X-Requested-With", "rumbo-web")
        try:
            with self.op.open(req, timeout=30) as r:
                return r.status, _cuerpo(r.read(), r.headers), dict(r.headers)
        except urllib.error.HTTPError as e:
            return e.code, _cuerpo(e.read(), e.headers), dict(e.headers)

    def cookie(self) -> str | None:
        return next((c.value for c in self.jar if c.name == "rumbo_session"), None)

    def poner_cookie(self, valor: str) -> None:
        c = next(c for c in self.jar if c.name == "rumbo_session")
        c.value = valor


def _cuerpo(raw: bytes, h) -> dict | str:
    try:
        return json.loads(raw) if raw else {}
    except ValueError:
        return raw.decode(errors="replace")


def caso(cid: str, ok: bool, detalle: str = "") -> None:
    resultados.append((cid, ok, detalle))
    print(f"{'PASA ' if ok else 'FALLA'}  {cid:10s} {detalle}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gateway", default="http://localhost:8000")
    base = ap.parse_args().gateway
    email = f"qa-{uuid.uuid4().hex[:8]}@rumbo.pe"

    # HU-001
    c = Cliente(base)
    s, b, _ = c.pedir("POST", "/auth/registro", {"nombre": "Ana QA", "email": email, "password": "clave1234",
                                                  "rol": "emprendedor", "acepta_terminos": True})
    caso("QA-001-1", s == 201 and b.get("rol") == "emprendedor", f"status {s}")
    s, b, _ = c.pedir("POST", "/auth/registro", {"nombre": "Ana QA", "email": email.upper(), "password": "clave1234",
                                                  "rol": "aliado", "acepta_terminos": True})
    caso("QA-001-2", s == 409 and b.get("detail") == "Este correo ya está registrado", f"status {s}")
    s, b, _ = c.pedir("POST", "/auth/registro", {"nombre": "Ana QA", "email": "x" + email, "password": "abc",
                                                  "rol": "emprendedor", "acepta_terminos": True})
    reglas = {e["mensaje"] for e in b.get("errores", []) if e["campo"] == "password"} if isinstance(b, dict) else set()
    caso("QA-001-3", s == 422 and {"Al menos 8 caracteres", "Al menos un número"} <= reglas, f"status {s}, reglas {sorted(reglas)}")

    # HU-002
    for cuenta, rol in [("emprendedor@rumbo.pe", "emprendedor"), ("aliado@rumbo.pe", "aliado"), ("admin@rumbo.pe", "admin")]:
        cc = Cliente(base)
        s, b, h = cc.pedir("POST", "/auth/login", {"email": cuenta, "password": SEED_PASSWORD})
        httponly = "httponly" in h.get("Set-Cookie", h.get("set-cookie", "")).lower()
        caso("QA-002-1", s == 200 and b.get("rol") == rol and httponly, f"{cuenta} -> {rol}, cookie httpOnly={httponly}")
    s1, b1, _ = Cliente(base).pedir("POST", "/auth/login", {"email": email, "password": "incorrecta1"})
    s2, b2, _ = Cliente(base).pedir("POST", "/auth/login", {"email": "nadie" + email, "password": "clave1234"})
    caso("QA-002-2", s1 == s2 == 401 and b1.get("detail") == b2.get("detail") == "Correo o contraseña incorrectos",
         "mismo mensaje exista o no el correo")
    bloq = f"bloq-{uuid.uuid4().hex[:6]}@rumbo.pe"
    Cliente(base).pedir("POST", "/auth/registro", {"nombre": "Bloqueo", "email": bloq, "password": "clave1234",
                                                   "rol": "emprendedor", "acepta_terminos": True})
    for _ in range(5):
        Cliente(base).pedir("POST", "/auth/login", {"email": bloq, "password": "mala12345"})
    s, b, _ = Cliente(base).pedir("POST", "/auth/login", {"email": bloq, "password": "clave1234"})
    caso("QA-002-3", s == 423, f"status {s}: {b.get('detail') if isinstance(b, dict) else b}")

    # HU-003
    aliado = Cliente(base)
    aliado.pedir("POST", "/auth/login", {"email": "aliado@rumbo.pe", "password": SEED_PASSWORD})
    s, _, _ = aliado.pedir("GET", "/admin/metricas")
    caso("QA-003-3", s == 403, f"aliado -> /admin/metricas = {s}")
    s, _, _ = Cliente(base).pedir("GET", "/auth/me")
    caso("QA-003-x", s == 401, f"sin sesión -> /auth/me = {s}")
    s, _, _ = Cliente(base).pedir("POST", "/auth/registro", {"nombre": "x"}, csrf=False)
    caso("CSRF", s == 403, f"POST sin X-Requested-With = {s}")

    # HU-004
    u = Cliente(base)
    u.pedir("POST", "/auth/login", {"email": email, "password": "clave1234"})
    viejo = u.cookie()
    s_out, _, _ = u.pedir("POST", "/auth/logout")
    otro = Cliente(base)
    otro.pedir("POST", "/auth/login", {"email": email, "password": "clave1234"})
    otro.poner_cookie(viejo or "")
    s, b, _ = otro.pedir("GET", "/auth/me")
    caso("QA-004-1", s_out == 204, f"logout = {s_out}")
    caso("QA-004-2", s == 401, f"reusar cookie cerrada = {s} ({b.get('codigo') if isinstance(b, dict) else ''})")

    # HU-025
    admin = Cliente(base)
    admin.pedir("POST", "/auth/login", {"email": "admin@rumbo.pe", "password": SEED_PASSWORD})
    time.sleep(3)  # el worker de telemetría procesa los eventos de forma asíncrona
    s, b, _ = admin.pedir("GET", "/admin/metricas")
    kpis = {k["id"]: k for k in b.get("kpis", [])} if isinstance(b, dict) else {}
    registro = next((e["usuarios"] for e in b.get("embudo", []) if e["paso"] == "Registro"), 0) if isinstance(b, dict) else 0
    caso("QA-025-1", s == 200 and registro >= 1 and kpis.get("A-09", {}).get("valor") is not None,
         f"embudo Registro={registro}, A-09={kpis.get('A-09', {}).get('valor')} ms, A-11={kpis.get('A-11', {}).get('valor')}%")
    s, b, h = admin.pedir("GET", "/admin/metricas.csv")
    caso("QA-025-2", s == 200 and isinstance(b, str) and b.startswith("id,nombre,valor,meta,cumple"), f"CSV status {s}")

    fallas = [r for r in resultados if not r[1]]
    print(f"\n{len(resultados) - len(fallas)}/{len(resultados)} casos pasan")
    raise SystemExit(1 if fallas else 0)


if __name__ == "__main__":
    main()
