"""QA automático de la Iteración 5 (Calidad y cierre · HU-026 y HU-027) contra el entorno de docker compose.
Solo librería estándar. Uso:  python scripts/qa_iteracion_5.py  [--gateway http://localhost:8000] [--web http://localhost:3000]
Crea emprendedores nuevos, edita su negocio, regenera el análisis y elimina una cuenta. La baja en negocio e inteligencia
llega por el evento UsuarioEliminado (negocio-worker e inteligencia-worker): se espera hasta 60 s."""
from __future__ import annotations

import argparse
import os
import sys
import time
import urllib.error
import urllib.request
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa_iteracion_2 import Cliente  # noqa: E402
from qa_iteracion_4a import emprendedor  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

resultados: list[tuple[str, bool, str]] = []


def caso(cid: str, ok: bool, detalle: str = "") -> None:
    resultados.append((cid, ok, detalle))
    print(f"{'PASA ' if ok else 'FALLA'}  {cid:10s} {detalle}")


def esperar(fn, limite_s: int = 60):
    """Reintenta fn() cada 2 s (respeta el límite de 60 solicitudes por minuto del gateway)."""
    t0 = time.time()
    while True:
        r = fn()
        if r or time.time() - t0 > limite_s:
            return r, round(time.time() - t0, 1)
        time.sleep(2)


def web(base: str, ruta: str) -> tuple[int, str]:
    try:
        with urllib.request.urlopen(base.rstrip("/") + ruta, timeout=30) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except OSError as e:
        return 0, str(e)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gateway", default="http://localhost:8000")
    ap.add_argument("--web", default="http://localhost:3000")
    args = ap.parse_args()
    base = args.gateway

    # ------------------------------------------------------------ HU-026 estados de error
    nuevo, _ = emprendedor(base, None)
    s, b, h = nuevo.pedir("GET", "/analisis/actual")
    tipo = next((v for k, v in h.items() if k.lower() == "content-type"), "")   # el gateway la envía en minúsculas
    caso("QA-026-1", s == 404 and isinstance(b, dict) and b.get("codigo") == "ANL-SIN" and "problem+json" in tipo,
         f"sin análisis = {s} {b.get('codigo') if isinstance(b, dict) else b} ({tipo}); la web muestra la pantalla 24 con su avance")
    s, b, _ = nuevo.pedir("GET", "/ruta-que-no-existe")
    caso("QA-026-2", s == 404 and isinstance(b, dict) and b.get("codigo") == "GW-404" and "Traceback" not in str(b),
         f"ruta inexistente en el gateway = {s} {b.get('codigo') if isinstance(b, dict) else '?'}, sin trazas internas")
    s, html = web(args.web, "/pagina-que-no-existe")
    caso("QA-026-3", s == 404 and "No encontramos esta página" in html and "Volver al inicio" in html,
         f"página inexistente en la web = {s} con «No encontramos esta página» y «Volver al inicio»")
    s, b, _ = nuevo.pedir("POST", "/negocio/reanalizar")
    caso("QA-027-b", s == 409 and isinstance(b, dict) and b.get("codigo") == "ONB-INCOMPLETO",
         f"regenerar sin onboarding = {s} {b.get('codigo') if isinstance(b, dict) else '?'}")

    # ------------------------------------------------------------ HU-027 esc. 1: editar y regenerar
    e, email = emprendedor(base, f"Dulce QA5 {uuid.uuid4().hex[:6]}")
    previo, seg = esperar(lambda: (lambda r: r[1] if r[0] == 200 else None)(e.pedir("GET", "/analisis/actual")))
    id_previo = previo.get("id") if isinstance(previo, dict) else None
    s, n, _ = e.pedir("PUT", "/negocio", {"nombre": "Dulce QA5 editado", "distrito": "Comas", "antiguedad": "menos_1_anio",
                                          "canales": ["instagram", "whatsapp"]})
    s2, f, _ = e.pedir("PUT", "/negocio/finanzas", {"capital": 2000, "presupuesto_mensual": 300, "objetivo": "primeras_ventas"})
    caso("QA-027-1a", s == 200 and n.get("distrito") == "Comas" and n.get("onboarding_completado") is True
         and s2 == 200 and f.get("capital") == 2000,
         f"edita distrito y capital después del onboarding ({s}/{s2}); el negocio sigue completo (publica NegocioActualizado)")
    s, r, _ = e.pedir("POST", "/negocio/reanalizar")
    id_nuevo = r.get("analisis_id") if isinstance(r, dict) else None
    actual, seg2 = esperar(lambda: (lambda x: x[1] if x[0] == 200 and x[1].get("id") == id_nuevo else None)(e.pedir("GET", "/analisis/actual")))
    caso("QA-027-1b", s == 202 and bool(id_previo) and bool(id_nuevo) and id_nuevo != id_previo and bool(actual),
         f"«Regenerar análisis y plan» = {s}; inteligencia crea un análisis nuevo en {seg2} s (el anterior queda en el historial)")

    # ------------------------------------------------------------ HU-027 perfil
    s, u, _ = e.pedir("PATCH", "/cuenta", {"nombre": "Ana QA Editada"})
    _, me, _ = e.pedir("GET", "/auth/me")
    s_vacio = e.pedir("PATCH", "/cuenta", {"nombre": " "})[0]
    caso("QA-027-p", s == 200 and me.get("nombre") == "Ana QA Editada" and s_vacio == 422,
         f"cambia el nombre ({s}); nombre vacío = {s_vacio}")

    # ------------------------------------------------------------ HU-027 esc. 3 y esc. 2: eliminar cuenta
    s, b, _ = e.pedir("DELETE", "/cuenta", {"confirmacion_email": "otro@rumbo.pe"})
    s_me = e.pedir("GET", "/auth/me")[0]
    caso("QA-027-3", s == 422 and "El correo no coincide" in str(b) and s_me == 200,
         f"correo distinto = {s} «El correo no coincide»; la cuenta sigue activa ({s_me})")

    viejo = Cliente(base)                 # copia de la cookie: simula un token robado o aún no vencido
    for c in e.jar:
        viejo.jar.set_cookie(c)
    s, _, _ = e.pedir("DELETE", "/cuenta", {"confirmacion_email": email.upper()})
    s_me = viejo.pedir("GET", "/auth/me")[0]
    s_login = Cliente(base).pedir("POST", "/auth/login", {"email": email, "password": "clave1234"})[0]
    caso("QA-027-2a", s == 204 and s_me == 401 and s_login in (401, 403),
         f"eliminar con el correo correcto = {s}; la sesión queda revocada ({s_me}) y ya no puede entrar ({s_login})")

    neg, seg3 = esperar(lambda: viejo.pedir("GET", "/negocio")[0] == 404)
    anl, seg4 = esperar(lambda: viejo.pedir("GET", "/analisis/actual")[0] == 404)
    s_plan = viejo.pedir("GET", "/planes/actual")[0]
    s_mp, mps, _ = viejo.pedir("GET", "/megaprompts")
    caso("QA-027-2b", neg and anl and s_plan == 404 and (s_mp == 404 or mps == []),
         f"UsuarioEliminado: negocio dado de baja en {seg3} s; análisis, planes y megaprompts borrados en {seg4} s "
         f"(planes = {s_plan}, megaprompts = {s_mp} {mps if s_mp == 200 else ''}); el negocio no se vuelve a crear")

    fallas = [r for r in resultados if not r[1]]
    print(f"\n{len(resultados) - len(fallas)}/{len(resultados)} casos pasan")
    raise SystemExit(1 if fallas else 0)


if __name__ == "__main__":
    main()
