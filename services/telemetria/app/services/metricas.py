"""Cálculo de las métricas del Bloque A (docs/03_METRICAS_Y_TRAZABILIDAD.md) a partir de eventos.
Funciones puras: reciben filas ya leídas de la BD y devuelven los KPI. Se prueban sin BD."""
from __future__ import annotations

import math
import statistics
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class FilaEvento:
    tipo: str
    usuario_id: str | None
    ocurrido_at: datetime
    data: dict


@dataclass(frozen=True)
class FilaRequest:
    status: int
    duracion_ms: int
    es_ruta_ia: bool


# (id, nombre, meta legible, función que decide si cumple)
METAS = {
    "A-01": ("Tasa de onboarding completo", "≥ 70%", lambda v: v >= 70),
    "A-02": ("Tiempo hasta el primer plan (mediana, min)", "≤ 10 min", lambda v: v <= 10),
    "A-03": ("Tasa de aprobación del plan", "≥ 60%", lambda v: v >= 60),
    "A-04": ("Ajustes promedio por plan aprobado", "≤ 2", lambda v: v <= 2),
    "A-05": ("Tasa de exportación de megaprompt", "≥ 40%", lambda v: v >= 40),
    "A-06": ("Conversión al marketplace", "≥ 15%", lambda v: v >= 15),
    "A-07": ("Ingreso por comisiones (S/)", "Informativo · base S/ 225/mes", None),
    "A-08": ("CTR de anuncios patrocinados (%)", "≥ 1%", lambda v: v >= 1),
    "A-09": ("Latencia p95 de la API sin IA (ms)", "< 800 ms", lambda v: v < 800),
    "A-10": ("Latencia p95 de la generación con IA (s)", "< 60 s", lambda v: v < 60),
    "A-11": ("Tasa de errores 5xx", "< 1%", lambda v: v < 1),
    "A-12": ("Tasa de fallo de la IA", "< 5%", lambda v: v < 5),
    "A-16": ("Avance real contra meta (mediana por negocio, %)", "Informativo", None),
}


def _pct(a: int, b: int) -> float | None:
    return round(a / b * 100, 1) if b else None


def percentil(valores: list[int], p: float) -> float | None:
    """Percentil por el método del rango más cercano (simple y explicable en la sustentación)."""
    if not valores:
        return None
    orden = sorted(valores)
    k = max(0, math.ceil(p * len(orden)) - 1)
    return float(orden[k])


def _usuarios(eventos: list[FilaEvento], tipo: str, filtro=lambda e: True) -> set[str]:
    return {e.usuario_id for e in eventos if e.tipo == tipo and e.usuario_id and filtro(e)}


def calcular(eventos: list[FilaEvento], requests: list[FilaRequest]) -> dict:
    emprendedores = _usuarios(eventos, "UsuarioRegistrado", lambda e: e.data.get("rol") == "emprendedor")
    onboarding = _usuarios(eventos, "OnboardingCompletado")
    con_plan = _usuarios(eventos, "PlanGenerado")
    aprobados = _usuarios(eventos, "PlanAprobado")
    exportados = _usuarios(eventos, "MegapromptExportado")
    cotizaron = _usuarios(eventos, "CotizacionSolicitada")

    # A-02: minutos desde el registro hasta el primer PlanGenerado, por usuario
    registro = {e.usuario_id: e.ocurrido_at for e in eventos if e.tipo == "UsuarioRegistrado" and e.usuario_id}
    primer_plan: dict[str, datetime] = {}
    for e in sorted((e for e in eventos if e.tipo == "PlanGenerado" and e.usuario_id), key=lambda e: e.ocurrido_at):
        primer_plan.setdefault(e.usuario_id, e.ocurrido_at)
    tiempos = [(primer_plan[u] - registro[u]).total_seconds() / 60 for u in primer_plan if u in registro]

    # A-04: versiones «ajustado» de los planes que terminaron aprobados, entre esos planes
    planes_aprobados = {e.data.get("plan_id") for e in eventos if e.tipo == "PlanAprobado" and e.data.get("plan_id")}
    ajustes = sum(1 for e in eventos if e.tipo == "PlanGenerado" and e.data.get("origen") == "ajustado"
                  and e.data.get("plan_id") in planes_aprobados)

    no_ia = [r.duracion_ms for r in requests if not r.es_ruta_ia]
    # A-10 y A-12: llamadas a la IA (evento LlamadaIARealizada de svc-inteligencia)
    llamadas = [e.data for e in eventos if e.tipo == "LlamadaIARealizada"]
    p95_ia = percentil([int(d.get("duracion_ms", 0)) for d in llamadas], 0.95)
    errores_5xx = sum(1 for r in requests if r.status >= 500)
    # A-16: último avance informado por cada negocio (evento VentaRegistrada de svc-negocio)
    ultimo_avance: dict[str, float] = {}
    for e in sorted((e for e in eventos if e.tipo == "VentaRegistrada"), key=lambda e: e.ocurrido_at):
        ultimo_avance[e.data.get("negocio_id") or e.usuario_id] = float(e.data.get("avance_pct", 0))

    # A-07: suma de comisiones de los trabajos cerrados (RN-01). A-08: clics / impresiones de anuncios
    comisiones = sum(float(e.data.get("comision_monto", 0)) for e in eventos if e.tipo == "TrabajoCerrado")
    interacciones = [e.data.get("tipo") for e in eventos if e.tipo == "AnuncioInteraccion"]
    impresiones = interacciones.count("impresion")

    valores = {
        "A-01": _pct(len(onboarding & emprendedores), len(emprendedores)),
        "A-02": round(statistics.median(tiempos), 1) if tiempos else None,
        "A-03": _pct(len(aprobados & con_plan), len(con_plan)),
        "A-04": round(ajustes / len(planes_aprobados), 1) if planes_aprobados else None,
        "A-05": _pct(len(exportados & aprobados), len(aprobados)),
        "A-06": _pct(len(cotizaron & aprobados), len(aprobados)),
        "A-07": round(comisiones, 2) if any(e.tipo == "TrabajoCerrado" for e in eventos) else None,
        "A-08": _pct(interacciones.count("clic"), impresiones),
        "A-09": percentil(no_ia, 0.95),
        "A-10": round(p95_ia / 1000, 1) if p95_ia is not None else None,
        "A-11": _pct(errores_5xx, len(requests)),
        "A-12": _pct(sum(1 for d in llamadas if not d.get("exito")), len(llamadas)),
        "A-16": round(statistics.median(ultimo_avance.values()), 1) if ultimo_avance else None,
    }
    kpis = [{"id": k, "nombre": METAS[k][0], "valor": v, "meta": METAS[k][1],
             "cumple": None if v is None or METAS[k][2] is None else METAS[k][2](v)} for k, v in valores.items()]
    embudo = [
        {"paso": "Registro", "usuarios": len(emprendedores)},
        {"paso": "Onboarding completo", "usuarios": len(onboarding & emprendedores)},
        {"paso": "Análisis completado", "usuarios": len(_usuarios(eventos, "AnalisisCompletado"))},
        {"paso": "Plan generado", "usuarios": len(con_plan)},
        {"paso": "Plan aprobado", "usuarios": len(aprobados)},
        {"paso": "Megaprompt exportado", "usuarios": len(exportados)},
        {"paso": "Cotización a un aliado", "usuarios": len(cotizaron)},
        {"paso": "Aliado contratado", "usuarios": len(_usuarios(eventos, "TrabajoCerrado"))},
    ]
    return {"kpis": kpis, "embudo": embudo, "total_eventos": len(eventos), "total_requests": len(requests)}


def a_csv(resultado: dict) -> str:
    filas = ["id,nombre,valor,meta,cumple"]
    for k in resultado["kpis"]:
        valor = "" if k["valor"] is None else k["valor"]
        cumple = "" if k["cumple"] is None else ("si" if k["cumple"] else "no")
        filas.append(f'{k["id"]},"{k["nombre"]}",{valor},"{k["meta"]}",{cumple}')
    return "\n".join(filas) + "\n"
