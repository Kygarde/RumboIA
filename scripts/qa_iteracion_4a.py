"""QA automático de la Iteración 4A (Megaprompt y ventas · HU-017, HU-018, HU-019) contra el entorno de docker compose.
Solo librería estándar. Uso:  python scripts/qa_iteracion_4a.py  [--gateway http://localhost:8000]
Crea un emprendedor, completa su onboarding, espera el plan, lo aprueba y prueba la exportación y el seguimiento de ventas.
El seguimiento depende de que negocio-worker consuma PlanAprobado (evento asíncrono): se espera hasta 30 s."""
from __future__ import annotations

import argparse
import os
import re
import sys
import time
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa_iteracion_2 import SEED_PASSWORD, Cliente  # noqa: E402
from qa_iteracion_3b import LOS_OLIVOS  # noqa: E402
from qa_iteracion_3c import plan_listo  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

resultados: list[tuple[str, bool, str]] = []
TITULOS = ["# ROL", "# CONTEXTO DEL NEGOCIO", "# POSICIONAMIENTO", "# ANÁLISIS 4P", "# PLAN APROBADO", "# PRESUPUESTO",
           "# TAREA", "# RESTRICCIONES Y FORMATO DE SALIDA"]
TODAS = ["perfil", "posicionamiento", "analisis_4p", "plan", "presupuesto"]
TITULAR = "Rosa Quispe Huamán"


def caso(cid: str, ok: bool, detalle: str = "") -> None:
    resultados.append((cid, ok, detalle))
    print(f"{'PASA ' if ok else 'FALLA'}  {cid:10s} {detalle}")


def emprendedor(base: str, nombre_negocio: str | None) -> tuple[Cliente, str]:
    c = Cliente(base)
    email = f"qa4a-{uuid.uuid4().hex[:8]}@rumbo.pe"
    c.pedir("POST", "/auth/registro", {"nombre": TITULAR, "email": email, "password": "clave1234", "rol": "emprendedor",
                                       "acepta_terminos": True})
    c.pedir("POST", "/auth/login", {"email": email, "password": "clave1234"})
    if nombre_negocio:
        c.pedir("PUT", "/negocio", {"nombre": nombre_negocio, "distrito": "Los Olivos", "antiguedad": "menos_1_anio",
                                    "canales": ["instagram", "whatsapp"]})
        for n, costo, precio in [("Torta de chocolate", 38, 65), ("Cheesecake de maracuyá", 30, 55), ("Alfajores x12", 9, 18)]:
            c.pedir("POST", "/negocio/productos", {"nombre": n, "costo": costo, "precio": precio})
        c.pedir("PUT", "/negocio/finanzas", {"capital": 1500, "presupuesto_mensual": 300, "objetivo": "primeras_ventas"})
        c.pedir("PUT", "/negocio/zona", {"lat": LOS_OLIVOS[0], "lng": LOS_OLIVOS[1], "radio_km": 2})
        c.pedir("POST", "/negocio/onboarding/completar")
    return c, email


def seguimiento_listo(c: Cliente, limite_s: int = 30) -> tuple[int, dict, float]:
    t0 = time.time()
    while True:
        s, b, _ = c.pedir("GET", "/negocio/seguimiento")
        if s == 200 or time.time() - t0 > limite_s:
            return s, (b if isinstance(b, dict) else {}), round(time.time() - t0, 1)
        time.sleep(1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gateway", default="http://localhost:8000")
    base = ap.parse_args().gateway

    a, email = emprendedor(base, "Dulce Mía QA 4A")
    otro, _ = emprendedor(base, None)
    p, _ = plan_listo(a)
    pid = p.get("id")
    cuerpo = {"ia_destino": "generico", "secciones": TODAS, "tarea": "calendario"}

    # ------------------------------------------------------------ antes de aprobar
    s, b, _ = a.pedir("POST", f"/planes/{pid}/megaprompt", cuerpo)
    caso("QA-017-3", s == 409 and b.get("detail") == "Aprueba tu plan para exportarlo", f"plan en borrador -> {s} «{b.get('detail')}»")
    s, h, _ = a.pedir("GET", "/megaprompts")
    caso("QA-018-3", s == 200 and h == [], f"sin exportaciones -> {s}, {h} (la web muestra «Aún no exportaste ningún plan»)")
    s, b, _ = a.pedir("GET", "/negocio/seguimiento")
    s2, _, _ = a.pedir("POST", "/negocio/ventas", {"monto": 65})
    caso("QA-019-0", s == 404 and b.get("codigo") == "SEG-SIN-PLAN" and s2 == 404, f"sin plan aprobado: seguimiento {s}, venta {s2}")

    a.pedir("POST", f"/planes/{pid}/aprobar")

    # ------------------------------------------------------------ HU-017
    s, vp, _ = a.pedir("POST", f"/planes/{pid}/megaprompt?vista_previa=true", cuerpo)
    s_h, h, _ = a.pedir("GET", "/megaprompts")
    caso("QA-017-1b", s == 200 and vp.get("id") is None and h == [], f"vista previa = {s} ({vp.get('palabras')} palabras), no se guarda")
    s, m1, _ = a.pedir("POST", f"/planes/{pid}/megaprompt", cuerpo)
    texto = m1.get("contenido_md", "") if isinstance(m1, dict) else ""
    titulos = [x for x in texto.splitlines() if x.startswith("# ")]
    caso("QA-017-1", s == 201 and titulos == TITULOS and m1.get("palabras", 0) > 150,
         f"generar = {s}: {len(titulos)} secciones, {m1.get('palabras')} palabras; listo para copiar o descargar .md")
    caso("QA-017-2", email not in texto and TITULAR not in texto and "Quispe" not in texto and "@" not in texto
         and str(LOS_OLIVOS[0]) not in texto and not re.search(r"\b9\d{8}\b", texto) and "Los Olivos, Lima" in texto,
         "sin nombre del titular, correo, teléfono ni coordenadas; solo el distrito")
    s, b, _ = a.pedir("POST", f"/planes/{pid}/megaprompt", {"ia_destino": "generico", "secciones": [], "tarea": "calendario"})
    caso("QA-017-1c", s == 422, f"sin secciones = {s}")

    # ------------------------------------------------------------ HU-018
    a.pedir("POST", f"/planes/{pid}/megaprompt", {"ia_destino": "chatgpt", "secciones": TODAS, "tarea": "copys"})
    a.pedir("POST", f"/planes/{pid}/megaprompt", {"ia_destino": "claude", "secciones": ["plan", "presupuesto"], "tarea": "plan_accion"})
    s, h, _ = a.pedir("GET", "/megaprompts")
    h = h if isinstance(h, list) else []
    caso("QA-018-1", s == 200 and [x["ia_destino"] for x in h] == ["claude", "chatgpt", "generico"]
         and all(x["created_at"] and x["tarea"] for x in h),
         " · ".join(f"{x['ia_destino']}: {x['tarea']}" for x in h))
    caso("QA-018-2", bool(h) and h[-1]["contenido_md"] == texto, "el texto guardado es idéntico al generado (se copia tal cual)")
    s_o, h_o, _ = otro.pedir("GET", "/megaprompts")
    s_mp, _, _ = otro.pedir("POST", f"/planes/{pid}/megaprompt", cuerpo)
    caso("QA-003-2d", s_o == 200 and h_o == [] and s_mp == 404, f"otro emprendedor: historial {h_o}, exportar el plan ajeno = {s_mp}")

    # ------------------------------------------------------------ HU-019
    s, seg, espera = seguimiento_listo(a)
    caso("QA-019-meta", s == 200 and seg.get("plan_id") == pid and seg.get("pedidos_meta") == p.get("pedidos_meta")
         and seg.get("inversion_total") == p.get("inversion_total"),
         f"negocio-worker guardó la meta en {espera} s: {seg.get('pedidos_meta')} pedidos, inversión S/ {seg.get('inversion_total')}")
    for monto in (0, -5, "abc"):
        s, b, _ = a.pedir("POST", "/negocio/ventas", {"monto": monto})
        if s != 422 or (b.get("errores") or [{}])[0].get("mensaje") != "Ingresa un monto mayor a 0":
            break
    caso("QA-019-3", s == 422 and (b.get("errores") or [{}])[0].get("mensaje") == "Ingresa un monto mayor a 0",
         f"S/ 0, -5 y «abc» = 422 «{(b.get('errores') or [{}])[0].get('mensaje')}»")
    s, prods, _ = a.pedir("GET", "/negocio/productos")
    torta = next((x for x in prods if x["nombre"] == "Torta de chocolate"), {}) if isinstance(prods, list) else {}
    s, v1, _ = a.pedir("POST", "/negocio/ventas", {"monto": 65, "producto_id": torta.get("id")})
    s2, v2, _ = a.pedir("POST", "/negocio/ventas", {"monto": "18.50"})
    caso("QA-019-1", s == 201 and s2 == 201 and v2.get("pedidos") == 2 and v2.get("ventas_total") == 83.5
         and v2.get("serie", [{}])[0].get("real") == 2 and v1.get("recientes", [{}])[0].get("producto") == "Torta de chocolate",
         f"2 ventas: pedidos {v2.get('pedidos')}/{v2.get('pedidos_meta')}, S/ {v2.get('ventas_total')}, avance {v2.get('avance_pct')}%, "
         f"semana 1 real {v2.get('serie', [{}])[0].get('real')} vs meta {v2.get('serie', [{}])[0].get('meta')}")
    caso("QA-019-2", v2.get("semana_actual") == 1 and v2.get("sugerencia") is None,
         "semana 1: aún no hay sugerencia; la de la semana 3 (< 70%) se prueba con reloj simulado en test_hu019_esc2")
    otro_prod = otro.pedir("POST", "/negocio/ventas", {"monto": 10, "producto_id": torta.get("id")})[0]
    caso("QA-003-2e", otro_prod == 404, f"otro emprendedor sin plan aprobado registra venta con un producto ajeno = {otro_prod}")

    # ------------------------------------------------------------ métricas A-05, A-16
    admin = Cliente(base)
    admin.pedir("POST", "/auth/login", {"email": "admin@rumbo.pe", "password": SEED_PASSWORD})
    time.sleep(3)
    s, mt, _ = admin.pedir("GET", "/admin/metricas")
    k = {x["id"]: x for x in mt.get("kpis", [])} if isinstance(mt, dict) else {}
    emb = {x["paso"]: x["usuarios"] for x in mt.get("embudo", [])} if isinstance(mt, dict) else {}
    caso("A-05/A-16", s == 200 and k.get("A-05", {}).get("valor") is not None and k.get("A-16", {}).get("valor") is not None
         and emb.get("Megaprompt exportado", 0) >= 1,
         f"A-05 = {k.get('A-05', {}).get('valor')}%, A-16 = {k.get('A-16', {}).get('valor')}%, embudo megaprompt {emb.get('Megaprompt exportado')}")

    fallas = [r for r in resultados if not r[1]]
    print(f"\n{len(resultados) - len(fallas)}/{len(resultados)} casos pasan")
    raise SystemExit(1 if fallas else 0)


if __name__ == "__main__":
    main()
