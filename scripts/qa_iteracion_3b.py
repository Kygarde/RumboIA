"""QA automático de la Iteración 3B (Análisis · HU-009 a HU-012) contra el entorno de docker compose.
Solo librería estándar. Uso:  python scripts/qa_iteracion_3b.py  [--gateway http://localhost:8000]
Crea emprendedores de prueba, completa su onboarding y espera a que svc-inteligencia termine el análisis.
Las marcas «#falla-fuente» y «#falla-ia» en el nombre del negocio activan los fallos de prueba del proveedor fake."""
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
LOS_OLIVOS = (-11.991, -77.072)


def caso(cid: str, ok: bool, detalle: str = "") -> None:
    resultados.append((cid, ok, detalle))
    print(f"{'PASA ' if ok else 'FALLA'}  {cid:10s} {detalle}")


def onboarding(base: str, nombre: str, radio: float) -> Cliente:
    c = Cliente(base)
    email = f"qa3b-{uuid.uuid4().hex[:8]}@rumbo.pe"
    c.pedir("POST", "/auth/registro", {"nombre": "QA Análisis", "email": email, "password": "clave1234",
                                       "rol": "emprendedor", "acepta_terminos": True})
    c.pedir("POST", "/auth/login", {"email": email, "password": "clave1234"})
    c.pedir("PUT", "/negocio", {"nombre": nombre, "distrito": "Los Olivos", "antiguedad": "menos_1_anio",
                                "canales": ["instagram", "whatsapp"]})
    for n, costo, precio in [("Torta de chocolate", 38, 65), ("Cheesecake de maracuyá", 30, 55), ("Alfajores x12", 9, 18)]:
        c.pedir("POST", "/negocio/productos", {"nombre": n, "costo": costo, "precio": precio})
    c.pedir("PUT", "/negocio/finanzas", {"capital": 1500, "presupuesto_mensual": 300, "objetivo": "primeras_ventas"})
    c.pedir("PUT", "/negocio/zona", {"lat": LOS_OLIVOS[0], "lng": LOS_OLIVOS[1], "radio_km": radio})
    c.pedir("POST", "/negocio/onboarding/completar")
    return c


def esperar(c: Cliente, ruta: str = "/analisis/actual", limite_s: int = 90) -> tuple[dict, list[str], float]:
    """Hace polling como la pantalla 08. Devuelve el estado final, los estados vistos y los segundos que tardó."""
    t0, vistos, b = time.time(), [], {}
    while time.time() - t0 < limite_s:
        s, b, _ = c.pedir("GET", ruta)
        if s == 200:
            if not vistos or vistos[-1] != b["estado"]:
                vistos.append(b["estado"])
            if b["estado"] in ("completado", "fallido"):
                break
        time.sleep(0.7)
    return b if isinstance(b, dict) else {}, vistos, round(time.time() - t0, 1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gateway", default="http://localhost:8000")
    base = ap.parse_args().gateway

    a = onboarding(base, "Dulce Mía QA", 2)
    est, vistos, seg = esperar(a)  # polling inmediato, como la pantalla 08
    # Los demás casos se lanzan juntos: el worker los procesa en orden
    b = onboarding(base, "Pastelería Chica QA", 0.5)
    f = onboarding(base, "Falla Fuente QA #falla-fuente", 2)
    ia = onboarding(base, "Falla IA QA #falla-ia", 2)
    sin = Cliente(base)
    email = f"qa3b-sin-{uuid.uuid4().hex[:6]}@rumbo.pe"
    sin.pedir("POST", "/auth/registro", {"nombre": "Sin análisis", "email": email, "password": "clave1234",
                                         "rol": "emprendedor", "acepta_terminos": True})
    sin.pedir("POST", "/auth/login", {"email": email, "password": "clave1234"})

    # HU-009 esc. 1
    etapas = [e["estado"] for e in est.get("etapas", [])]
    caso("QA-009-1", est.get("estado") == "completado" and est.get("competidores_encontrados") == 14 and etapas == ["hecha"] * 4,
         f"{est.get('competidores_encontrados')} competidores en {seg} s; estados vistos {vistos}; "
         f"etapa 1: «{(est.get('etapas') or [{}])[0].get('detalle')}»")
    caso("QA-009-1b", len(vistos) >= 2 and est.get("progreso_pct") == 100, "el avance cambia por etapas hasta 100%")
    aid = est.get("id")

    # HU-010
    s, cs, _ = a.pedir("GET", f"/analisis/{aid}/competidores")
    ok = s == 200 and isinstance(cs, list) and len(cs) == 14 and all(c["distancia_km"] <= 2 and c["amenaza"] in ("alta", "media", "baja") for c in cs)
    conteo = {n: sum(1 for c in cs if c["amenaza"] == n) for n in ("alta", "media", "baja")} if isinstance(cs, list) else {}
    caso("QA-010-1", ok, f"14 competidores dentro de 2 km: {conteo}")
    s, altas, _ = a.pedir("GET", f"/analisis/{aid}/competidores?amenaza=alta")
    caso("QA-010-2", s == 200 and isinstance(altas, list) and len(altas) == conteo.get("alta") and all(c["amenaza"] == "alta" for c in altas),
         f"filtro «Amenaza alta» = {len(altas) if isinstance(altas, list) else s}")
    s, b_sin, _ = sin.pedir("GET", "/analisis/actual")
    caso("QA-010-3", s == 404 and b_sin.get("codigo") == "ANL-SIN", f"sin onboarding -> {s} (la web muestra el estado vacío 24)")

    # HU-011
    s, p, _ = a.pedir("GET", f"/analisis/{aid}/posicionamiento")
    frases = [x for x in p.get("lectura", "").split(". ") if x] if isinstance(p, dict) else []
    caso("QA-011-1", s == 200 and p.get("cuadrante") in ("premium", "valor", "economico", "riesgo") and len(p.get("competidores", [])) >= 3,
         f"cuadrante {p.get('cuadrante')}, Tú en ({p.get('x_precio')}, {p.get('y_calidad')})")
    caso("QA-011-2", 2 <= len(frases) <= 3 and "S/" in p.get("lectura", ""), f"lectura: «{p.get('lectura', '')[:110]}…»")
    caso("QA-011-3", p.get("es_referencial") is False, "13 competidores con precio: no es referencial (el caso < 3 se cubre en pruebas unitarias)")

    # HU-012
    s, d, _ = a.pedir("GET", f"/analisis/{aid}/diagnostico-4p")
    ok = s == 200 and [x["p"] for x in d] == ["producto", "precio", "plaza", "promocion"] and all(x["hallazgos"] and 0 <= x["puntaje"] <= 10 for x in d)
    caso("QA-012-1", ok, "puntajes " + (", ".join(f"{x['p']} {x['puntaje']}/10" for x in d) if isinstance(d, list) else str(s)))
    precio = d[1]["hallazgos"][0] if ok else {}
    caso("QA-012-2", "%" in precio.get("texto", "") and "S/" in precio.get("evidencia", ""),
         f"«{precio.get('texto')}» · evidencia: {precio.get('evidencia')}")

    # IDOR sobre el análisis
    codigos = [b.pedir("GET", f"/analisis/{aid}{r}")[0] for r in ("", "/competidores", "/posicionamiento", "/diagnostico-4p")]
    caso("QA-003-2b", codigos == [404] * 4, f"otro emprendedor -> {codigos}")

    # HU-009 esc. 2: sin competidores y ampliar
    est_b, _, _ = esperar(b)
    detalle = (est_b.get("etapas") or [{}])[0].get("detalle")
    caso("QA-009-2", est_b.get("estado") == "completado" and est_b.get("competidores_encontrados") == 0, f"0,5 km: «{detalle}»")
    s, nuevo, _ = b.pedir("POST", f"/analisis/{est_b.get('id')}/ampliar", {"radio_km": 2})
    est_b2, _, seg2 = esperar(b, f"/analisis/{nuevo.get('id')}" if s == 202 else "/analisis/actual")
    caso("QA-009-2b", s == 202 and est_b2.get("competidores_encontrados") == 14, f"ampliar a 2 km = {s}; {est_b2.get('competidores_encontrados')} competidores en {seg2} s")

    # HU-009 esc. 3: falla la fuente y «Reintentar»
    est_f, _, _ = esperar(f)
    caso("QA-009-3", est_f.get("estado") == "fallido" and est_f.get("error_codigo") == "ANL-504", f"estado {est_f.get('estado')}, código {est_f.get('error_codigo')}")
    s, _, _ = f.pedir("POST", f"/analisis/{est_f.get('id')}/reintentar")
    est_f2, _, _ = esperar(f)
    caso("QA-009-3b", s == 202 and est_f2.get("estado") == "completado", f"reintentar = {s}; luego {est_f2.get('estado')}")

    # HU-012 esc. 3: JSON inválido 2 veces
    est_ia, _, _ = esperar(ia)
    caso("QA-012-3", est_ia.get("estado") == "fallido" and est_ia.get("error_codigo") == "ANL-IA", f"estado {est_ia.get('estado')}, código {est_ia.get('error_codigo')}")

    # A-10, A-12 y embudo en telemetría
    admin = Cliente(base)
    admin.pedir("POST", "/auth/login", {"email": "admin@rumbo.pe", "password": SEED_PASSWORD})
    time.sleep(3)
    s, m, _ = admin.pedir("GET", "/admin/metricas")
    k = {x["id"]: x for x in m.get("kpis", [])} if isinstance(m, dict) else {}
    emb = next((x["usuarios"] for x in m.get("embudo", []) if x["paso"] == "Análisis completado"), 0) if isinstance(m, dict) else 0
    caso("A-10/A-12", s == 200 and k.get("A-10", {}).get("valor") is not None and (k.get("A-12", {}).get("valor") or 0) > 0 and emb >= 1,
         f"A-10 = {k.get('A-10', {}).get('valor')} s, A-12 = {k.get('A-12', {}).get('valor')}% (incluye las fallas provocadas), "
         f"embudo «Análisis completado» = {emb}")

    fallas = [r for r in resultados if not r[1]]
    print(f"\n{len(resultados) - len(fallas)}/{len(resultados)} casos pasan")
    raise SystemExit(1 if fallas else 0)


if __name__ == "__main__":
    main()
