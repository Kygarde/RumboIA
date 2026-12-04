"""QA automático de la Iteración 3C (Plan · HU-013 a HU-016) contra el entorno de docker compose.
Solo librería estándar. Uso:  python scripts/qa_iteracion_3c.py  [--gateway http://localhost:8000]
Crea emprendedores de prueba, completa su onboarding y espera a que svc-inteligencia termine el análisis y el plan.
La marca «#sin-resenas» en el nombre del negocio hace que el dataset semilla no traiga reseñas (HU-016 esc. 3)."""
from __future__ import annotations

import argparse
import os
import sys
import time
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa_iteracion_2 import SEED_PASSWORD, Cliente  # noqa: E402
from qa_iteracion_3b import LOS_OLIVOS  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

resultados: list[tuple[str, bool, str]] = []
AVISO = "Estimación referencial. Ajusta según tus resultados reales."


def caso(cid: str, ok: bool, detalle: str = "") -> None:
    resultados.append((cid, ok, detalle))
    print(f"{'PASA ' if ok else 'FALLA'}  {cid:10s} {detalle}")


def onboarding(base: str, nombre: str, capital: float = 1500, presupuesto: float = 300) -> Cliente:
    c = Cliente(base)
    email = f"qa3c-{uuid.uuid4().hex[:8]}@rumbo.pe"
    c.pedir("POST", "/auth/registro", {"nombre": "QA Plan", "email": email, "password": "clave1234",
                                       "rol": "emprendedor", "acepta_terminos": True})
    c.pedir("POST", "/auth/login", {"email": email, "password": "clave1234"})
    c.pedir("PUT", "/negocio", {"nombre": nombre, "distrito": "Los Olivos", "antiguedad": "menos_1_anio",
                                "canales": ["instagram", "whatsapp"]})
    for n, costo, precio in [("Torta de chocolate", 38, 65), ("Cheesecake de maracuyá", 30, 55), ("Alfajores x12", 9, 18)]:
        c.pedir("POST", "/negocio/productos", {"nombre": n, "costo": costo, "precio": precio})
    c.pedir("PUT", "/negocio/finanzas", {"capital": capital, "presupuesto_mensual": presupuesto, "objetivo": "primeras_ventas"})
    c.pedir("PUT", "/negocio/zona", {"lat": LOS_OLIVOS[0], "lng": LOS_OLIVOS[1], "radio_km": 2})
    c.pedir("POST", "/negocio/onboarding/completar")
    c.t0 = time.time()
    return c


def plan_listo(c: Cliente, limite_s: int = 120, version_min: int = 1) -> tuple[dict, float]:
    """Polling como la pantalla 13: espera a que exista una versión del plan y no se esté generando."""
    t0, b = time.time(), {}
    while time.time() - t0 < limite_s:
        s, b, _ = c.pedir("GET", "/planes/actual")
        if s == 200 and isinstance(b, dict) and b.get("version", 0) >= version_min and not b.get("generando"):
            break
        if s == 200 and isinstance(b, dict) and b.get("error_codigo") and not b.get("generando"):
            break
        time.sleep(0.8)
    return (b if isinstance(b, dict) else {}), round(time.time() - t0, 1)


def textos(p: dict) -> str:
    return " ".join([e["descripcion"] for e in p.get("estrategias", [])] +
                    [a["descripcion"] + " " + a["canal"] for a in p.get("acciones", [])]).lower()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gateway", default="http://localhost:8000")
    base = ap.parse_args().gateway

    a = onboarding(base, "Dulce Mía QA 3C")
    chico = onboarding(base, "Capital Chico QA", capital=500, presupuesto=300)
    sin = onboarding(base, "Sin Reseñas QA #sin-resenas")
    otro = Cliente(base)
    email = f"qa3c-otro-{uuid.uuid4().hex[:6]}@rumbo.pe"
    otro.pedir("POST", "/auth/registro", {"nombre": "Otro", "email": email, "password": "clave1234", "rol": "emprendedor",
                                          "acepta_terminos": True})
    otro.pedir("POST", "/auth/login", {"email": email, "password": "clave1234"})

    # ------------------------------------------------------------ HU-013
    p, seg = plan_listo(a)
    seg_total = round(time.time() - a.t0, 1)
    ps = [e["p"] for e in p.get("estrategias", [])]
    semanas = sorted({x["semana"] for x in p.get("acciones", [])})
    caso("QA-013-1", p.get("estado") == "borrador" and p.get("version") == 1 and len(ps) == 3 and len(set(ps)) == 3
         and p.get("objetivo", "").startswith("Conseguir") and semanas and set(semanas) <= {1, 2, 3, 4},
         f"«{p.get('objetivo')}», estrategias {ps}, {len(p.get('acciones', []))} acciones en semanas {semanas}; "
         f"listo {seg_total} s después del onboarding (A-02)")
    pid = p.get("id")
    costos = [x["costo_estimado"] for x in p.get("acciones", [])]
    caso("QA-013-2", costos and max(costos) <= 300 and sum(costos) <= 300 and p.get("inversion_total") == round(sum(costos), 2),
         f"presupuesto S/ 300: acción más cara S/ {max(costos) if costos else '—'}, total S/ {sum(costos)}")
    s, b, _ = a.pedir("POST", "/planes", {})
    caso("QA-013-1b", s == 202 and b.get("id") == pid and b.get("version") == 1, f"POST /planes con plan existente = {s}, mismo plan, sin versión nueva")
    caso("QA-013-3", p.get("demorado") is False and "generando" in p,
         "el plan expone «generando» y «demorado» (> 60 s); la demora real se prueba en test_hu013_esc3 con reloj simulado")

    # ------------------------------------------------------------ HU-015
    s, inv, _ = a.pedir("GET", f"/planes/{pid}/inversion")
    dist = sum(x["monto"] for x in inv.get("distribucion", [])) if isinstance(inv, dict) else -1
    caso("QA-015-1", s == 200 and inv.get("monto_total") == round(dist, 2) and 0 < inv.get("pct_capital", 0) <= 20
         and 0 < inv.get("retorno_min", 0) < inv.get("retorno_max", 0) and len(inv.get("retorno_por_semana", [])) == 4,
         f"S/ {inv.get('monto_total')} ({inv.get('pct_capital')}% del capital) en {len(inv.get('distribucion', []))} canales; "
         f"retorno S/ {inv.get('retorno_min')}–{inv.get('retorno_max')}")
    caso("QA-015-3", inv.get("aviso") == AVISO, f"aviso: «{inv.get('aviso')}»")
    pc, _ = plan_listo(chico)
    s, ic, _ = chico.pedir("GET", f"/planes/{pc.get('id')}/inversion")
    caso("QA-015-2", s == 200 and ic.get("tope") == 100 and ic.get("monto_total", 999) <= 100 and ic.get("pct_capital", 99) <= 20,
         f"capital S/ 500 y presupuesto S/ 300: tope S/ {ic.get('tope')}, sugerido S/ {ic.get('monto_total')} ({ic.get('pct_capital')}%)")

    # ------------------------------------------------------------ HU-016
    aid = p.get("analisis_id")
    s, promos, _ = a.pedir("GET", f"/analisis/{aid}/promociones")
    promos = promos if isinstance(promos, list) else []
    caso("QA-016-1", s == 200 and len(promos) >= 3 and all(x["justificacion"] and x["costo_estimado"] > 0 for x in promos)
         and {x["tipo"] for x in promos} == {"precio", "temporada", "clientes_nuevos"},
         " · ".join(f"{x['titulo']} (S/ {x['costo_estimado']:g})" for x in promos))
    barata = min(promos, key=lambda x: x["costo_estimado"]) if promos else {}
    s, p2, _ = a.pedir("POST", f"/planes/{pid}/acciones", {"promocion_id": barata.get("id")})
    accion = next((x for x in p2.get("acciones", []) if x.get("promocion_id") == barata.get("id")), None) if isinstance(p2, dict) else None
    s_rep, _, _ = a.pedir("POST", f"/planes/{pid}/acciones", {"promocion_id": barata.get("id")})
    caso("QA-016-2", s == 201 and accion is not None and accion["p"] == "promocion" and s_rep == 409,
         f"agregar «{barata.get('titulo')}» = {s}, aparece en la semana {accion and accion['semana']}; repetir = {s_rep}")
    ps_sin, _ = plan_listo(sin)
    s, promos_sin, _ = sin.pedir("GET", f"/analisis/{ps_sin.get('analisis_id')}/promociones")
    promos_sin = promos_sin if isinstance(promos_sin, list) else []
    texto_sin = " ".join(x["titulo"] + " " + x["justificacion"] for x in promos_sin).lower()
    caso("QA-016-3", s == 200 and len(promos_sin) >= 3 and not any(x["basada_en_resenas"] for x in promos_sin)
         and "reseña" not in texto_sin and "★" not in texto_sin,
         f"zona sin reseñas: {len(promos_sin)} promociones basadas solo en precios y catálogo")

    # ------------------------------------------------------------ IDOR sobre el plan
    codigos = [otro.pedir("GET", f"/planes/{pid}/inversion")[0], otro.pedir("POST", f"/planes/{pid}/aprobar")[0],
               otro.pedir("POST", f"/planes/{pid}/ajustar", {"ajustes_rapidos": ["mas_rapido"]})[0],
               otro.pedir("POST", f"/planes/{pid}/regenerar")[0],
               otro.pedir("POST", f"/planes/{pid}/acciones", {"promocion_id": barata.get("id")})[0],
               otro.pedir("GET", f"/analisis/{aid}/promociones")[0]]
    s_sin, b_sin, _ = otro.pedir("GET", "/planes/actual")
    caso("QA-003-2c", codigos == [404] * 6 and s_sin == 404 and b_sin.get("codigo") == "PLN-SIN", f"otro emprendedor -> {codigos}; sin plan -> {s_sin}")

    # ------------------------------------------------------------ HU-014
    s, ap1, _ = a.pedir("POST", f"/planes/{pid}/aprobar")
    s2, _, _ = a.pedir("POST", f"/planes/{pid}/aprobar")
    caso("QA-014-1", s == 200 and ap1.get("estado") == "aprobado" and ap1.get("puede_exportar") is True and s2 == 409,
         f"aprobar = {s} ({ap1.get('estado')}, exportar habilitado: {ap1.get('puede_exportar')}); aprobar otra vez = {s2}")
    s, _, _ = a.pedir("POST", f"/planes/{pid}/ajustar", {"ajustes_rapidos": [], "comentario": "  "})
    caso("QA-014-2b", s == 422, f"ajustar sin elegir nada = {s}")
    tenia_delivery = "delivery" in textos(p)
    s, aj, _ = a.pedir("POST", f"/planes/{pid}/ajustar", {"ajustes_rapidos": ["sin_delivery"], "comentario": "Prefiero ferias, no delivery"})
    p3, seg3 = plan_listo(a, version_min=2)
    t3 = textos(p3)
    caso("QA-014-2", s == 202 and aj.get("generando") is True and p3.get("version") == 2 and p3.get("origen") == "ajustado"
         and "delivery" not in t3 and "feria" in t3 and p3.get("estado") == "borrador"
         and any(x.get("promocion_id") == barata.get("id") for x in p3.get("acciones", [])),
         f"ajustar = {s}; versión {p3.get('version')} en {seg3} s; antes con delivery: {tenia_delivery}, ahora con ferias; "
         f"la promoción agregada se conserva; vuelve a {p3.get('estado')}")
    vistos = [p3.get("regeneraciones_restantes_hoy")]
    for v in range(3, 7):
        s, _, _ = a.pedir("POST", f"/planes/{pid}/regenerar")
        pv, _ = plan_listo(a, version_min=v)
        vistos.append(pv.get("regeneraciones_restantes_hoy"))
    s, lim, _ = a.pedir("POST", f"/planes/{pid}/regenerar")
    s_aj, _, _ = a.pedir("POST", f"/planes/{pid}/ajustar", {"ajustes_rapidos": ["mas_rapido"]})
    caso("QA-014-3", vistos == [4, 3, 2, 1, 0] and s == 429 and lim.get("detail") == "Llegaste al límite diario de regeneraciones" and s_aj == 429,
         f"restantes {vistos}; sexto cambio = {s} «{lim.get('detail')}», ajustar = {s_aj}")

    # ------------------------------------------------------------ métricas A-02, A-03, A-04 y embudo
    admin = Cliente(base)
    admin.pedir("POST", "/auth/login", {"email": "admin@rumbo.pe", "password": SEED_PASSWORD})
    time.sleep(3)
    s, m, _ = admin.pedir("GET", "/admin/metricas")
    k = {x["id"]: x for x in m.get("kpis", [])} if isinstance(m, dict) else {}
    emb = {x["paso"]: x["usuarios"] for x in m.get("embudo", [])} if isinstance(m, dict) else {}
    caso("A-02/A-03/A-04", s == 200 and all(k.get(i, {}).get("valor") is not None for i in ("A-02", "A-03", "A-04"))
         and emb.get("Plan generado", 0) >= 3 and emb.get("Plan aprobado", 0) >= 1,
         f"A-02 = {k.get('A-02', {}).get('valor')} min, A-03 = {k.get('A-03', {}).get('valor')}%, A-04 = {k.get('A-04', {}).get('valor')}; "
         f"embudo plan generado {emb.get('Plan generado')}, aprobado {emb.get('Plan aprobado')}")

    fallas = [r for r in resultados if not r[1]]
    print(f"\n{len(resultados) - len(fallas)}/{len(resultados)} casos pasan")
    raise SystemExit(1 if fallas else 0)


if __name__ == "__main__":
    main()
