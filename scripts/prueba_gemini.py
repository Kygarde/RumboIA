"""Prueba real de svc-inteligencia con la Gemini API (la lanza INICIAR_RUMBO_GEMINI.bat). Solo librería estándar.
Crea 1 emprendedor de prueba, completa su onboarding y espera el análisis (posicionamiento + 4P) y el plan.
Gasta unas 4 llamadas del nivel gratuito. No imprime ni lee la API key. El nombre del negocio no viaja a la IA (RN-06).
Uso:  python scripts/prueba_gemini.py  [--gateway http://localhost:8000]"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa_iteracion_3b import esperar, onboarding  # noqa: E402
from qa_iteracion_3c import plan_listo  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

resultados: list[tuple[str, bool, str]] = []


def caso(cid: str, ok: bool, detalle: str = "") -> None:
    resultados.append((cid, ok, detalle))
    print(f"{'PASA ' if ok else 'FALLA'}  {cid:8s} {detalle}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gateway", default="http://localhost:8000")
    base = ap.parse_args().gateway

    c = onboarding(base, "Prueba Gemini", 2)
    est, vistos, seg = esperar(c, limite_s=240)
    caso("PG-1", est.get("estado") == "completado",
         f"análisis {est.get('estado')} en {seg} s (fuente: {est.get('fuente')}); estados vistos {vistos}")
    if est.get("estado") != "completado":
        etapa = next((e for e in est.get("etapas", []) if e.get("estado") != "hecha"), {})
        print(f"       código: {est.get('error_codigo')} · etapa: {etapa.get('nombre')} · {etapa.get('detalle')}")
        print("       Revisa la tabla de llamadas a la IA (abajo) y logs\\docker_logs.log.")
        return fin()

    aid = est["id"]
    s, p, _ = c.pedir("GET", f"/analisis/{aid}/posicionamiento")
    lectura = p.get("lectura", "") if isinstance(p, dict) else ""
    caso("PG-2", s == 200 and len(lectura) > 40, f"lectura del posicionamiento: «{lectura[:160]}…»")

    s, d, _ = c.pedir("GET", f"/analisis/{aid}/diagnostico-4p")
    ok = s == 200 and isinstance(d, list) and [x["p"] for x in d] == ["producto", "precio", "plaza", "promocion"]
    caso("PG-3", ok, "4P: " + (", ".join(f"{x['p']} {x['puntaje']}/10" for x in d) if ok else str(s)))
    if ok:
        print(f"       hallazgo de precio: «{d[1]['hallazgos'][0]['texto'][:140]}»")

    plan, seg_plan = plan_listo(c, limite_s=240)
    estrategias, acciones = plan.get("estrategias", []), plan.get("acciones", [])
    caso("PG-4", plan.get("version", 0) >= 1 and len(estrategias) == 3 and len(acciones) >= 4,
         f"plan v{plan.get('version')} en {seg_plan} s más: {len(estrategias)} estrategias, {len(acciones)} acciones"
         + (f", error {plan.get('error_codigo')}" if plan.get("error_codigo") else ""))
    if estrategias:
        print(f"       estrategia 1: «{estrategias[0].get('descripcion', '')[:140]}»")
    fin()


def fin() -> None:
    ok = sum(1 for _, r, _ in resultados if r)
    print(f"\nResultado: {ok}/{len(resultados)} casos pasan (prueba real con la Gemini API).")


if __name__ == "__main__":
    main()
