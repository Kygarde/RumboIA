"""Criterios de aceptación de HU-017 y HU-018 sobre la capa de servicios, y el evento PlanAprobado ampliado (HU-019)."""
import re
import uuid
from datetime import timedelta

import pytest

from app.services import reglas_megaprompt as RM
from rumbo_common.errores import ErrorDominio

from .conftest import identidad, snapshot

TODAS = list(RM.SECCIONES)
TITULOS = ["# ROL", "# CONTEXTO DEL NEGOCIO", "# POSICIONAMIENTO", "# ANÁLISIS 4P", "# PLAN APROBADO", "# PRESUPUESTO",
           "# TAREA", "# RESTRICCIONES Y FORMATO DE SALIDA"]


def _aprobado(ctx, snap=None):
    a = ctx.correr(snap)
    plan = ctx.psvc.generar_inicial(a.id, ctx.cid)
    return a, ctx.psvc.aprobar(ctx.yo, plan.id, ctx.cid)


# ---------------------------------------------------------------- HU-017
def test_hu017_esc1_exportar_con_8_secciones(ctx):
    _, plan = _aprobado(ctx)
    e = ctx.msvc.exportar(ctx.yo, plan.id, "generico", TODAS, "calendario", ctx.cid)
    titulos = [x for x in e.contenido_md.splitlines() if x.startswith("# ")]
    assert titulos == TITULOS
    assert e.palabras == len(e.contenido_md.split()) and e.palabras > 150
    assert e.tarea == "Crear calendario de publicaciones" and e.secciones == TODAS
    for dato in ("Torta de chocolate: S/ 65 (costo S/ 38, margen 42%)", "competidores en 2 km", "Producto 8/10",
                 "Objetivo: Conseguir 21 pedidos en 30 días", "Invertir S/ 255 este mes (17% del capital)", "Semana 1:"):
        assert dato in e.contenido_md, dato
    ev = ctx.pub.eventos[-1]
    assert ev.type == "MegapromptExportado" and ev.data == {"plan_id": str(plan.id), "ia_destino": "generico", "palabras": e.palabras}


def test_hu017_secciones_elegidas_y_tarea_libre(ctx):
    _, plan = _aprobado(ctx)
    e = ctx.msvc.vista_previa(ctx.yo, plan.id, "claude", ["plan"], "Escríbeme un guion para un video de 30 s")
    titulos = [x for x in e.contenido_md.splitlines() if x.startswith("# ")]
    assert titulos == ["# ROL", "# PLAN APROBADO", "# TAREA", "# RESTRICCIONES Y FORMATO DE SALIDA"]
    assert "Escríbeme un guion" in e.contenido_md and "Prioriza acciones de bajo costo" in e.contenido_md
    assert RM.NOTA_IA["claude"] in e.contenido_md
    assert not ctx.planes.exportaciones(ctx.yo.usuario_id)            # la vista previa no guarda


def test_hu017_esc2_sin_datos_personales(ctx):
    s = snapshot(nombre="Dulce Mía · pedidos al 987 654 321 o rosa.quispe@gmail.com")
    s["productos"][0]["nombre"] = "Torta (escríbeme a +51 912345678)"
    _, plan = _aprobado(ctx, s)
    e = ctx.msvc.exportar(ctx.yo, plan.id, "chatgpt", TODAS, "copys", ctx.cid)
    texto = e.contenido_md
    assert "@" not in texto and not re.search(r"9\d{2}\s?\d{3}\s?\d{3}", texto)
    assert "-11.991" not in texto and "-77.072" not in texto                     # sin coordenadas: solo el distrito
    assert "Los Olivos, Lima" in texto and "[dato omitido]" in texto


def test_hu017_esc3_plan_no_aprobado(ctx):
    a = ctx.correr()
    plan = ctx.psvc.generar_inicial(a.id, ctx.cid)
    with pytest.raises(ErrorDominio) as e:
        ctx.msvc.exportar(ctx.yo, plan.id, "generico", TODAS, "calendario", ctx.cid)
    assert e.value.status == 409 and e.value.detalle == "Aprueba tu plan para exportarlo"


def test_hu017_validacion_y_anti_idor(ctx):
    _, plan = _aprobado(ctx)
    for ia, secc, tarea, campo in (("bard", TODAS, "calendario", "ia_destino"), ("generico", [], "calendario", "secciones"),
                                   ("generico", ["otra"], "calendario", "secciones"), ("generico", TODAS, "x", "tarea")):
        with pytest.raises(ErrorDominio) as e:
            ctx.msvc.vista_previa(ctx.yo, plan.id, ia, secc, tarea)
        assert e.value.status == 422 and e.value.errores[0]["campo"] == campo
    with pytest.raises(ErrorDominio) as e:
        ctx.msvc.exportar(identidad(), plan.id, "generico", TODAS, "calendario", ctx.cid)
    assert e.value.status == 404


def test_hu017_ajustar_un_plan_aprobado_bloquea_la_exportacion(ctx):
    _, plan = _aprobado(ctx)
    ctx.psvc.solicitar_regeneracion(ctx.yo, plan.id)
    plan = ctx.psvc.ejecutar_generacion(plan.id, "regenerado", [], None, ctx.cid)    # vuelve a borrador
    with pytest.raises(ErrorDominio) as e:
        ctx.msvc.exportar(ctx.yo, plan.id, "generico", TODAS, "calendario", ctx.cid)
    assert e.value.codigo == "PLN-NO-APROBADO"


# ---------------------------------------------------------------- HU-018
def test_hu018_esc3_sin_historial(ctx):
    assert ctx.msvc.historial(ctx.yo) == []


def test_hu018_esc1_y_esc2_historial_y_reutilizar(ctx):
    _, plan = _aprobado(ctx)
    hechas = []
    for ia, tarea in (("generico", "calendario"), ("chatgpt", "copys"), ("claude", "plan_accion")):
        hechas.append(ctx.msvc.exportar(ctx.yo, plan.id, ia, TODAS, tarea, ctx.cid))
        ctx.reloj[0] += timedelta(minutes=1)
    h = ctx.msvc.historial(ctx.yo)
    assert [x.ia_destino for x in h] == ["claude", "chatgpt", "generico"]                      # la más reciente primero
    assert [x.tarea for x in h] == ["Detallar el plan de acción", "Escribir textos para anuncios", "Crear calendario de publicaciones"]
    assert h[0].contenido_md == hechas[2].contenido_md and h[0].created_at is not None          # se copia el texto guardado
    assert ctx.msvc.historial(identidad()) == []                                               # cada uno ve lo suyo


# ---------------------------------------------------------------- PlanAprobado ampliado (consumido por svc-negocio)
def test_plan_aprobado_lleva_inversion_por_semana_y_estrategia(ctx):
    _, plan = _aprobado(ctx)
    ev = ctx.pub.eventos[-1]
    v = ctx.psvc.version_actual(plan)
    assert ev.type == "PlanAprobado" and len(ev.data["inversion_por_semana"]) == 4
    assert sum(ev.data["inversion_por_semana"]) == ev.data["inversion_total"] == 255.0
    assert ev.data["estrategia_principal"] == v.estrategias[0].descripcion


# ---------------------------------------------------------------- reglas puras
@pytest.mark.parametrize("texto,esperado", [
    ("Escríbeme a ana.perez@correo.pe", "Escríbeme a [dato omitido]"),
    ("Pedidos al 987654321", "Pedidos al [dato omitido]"),
    ("Pedidos al +51 987-654-321", "Pedidos al [dato omitido]"),
    ("Torta de 3 pisos x12", "Torta de 3 pisos x12"),
    (None, ""),
])
def test_sanitizar(texto, esperado):
    assert RM.sanitizar(texto) == esperado


def test_tareas_conocidas_y_soles():
    assert RM.tarea_de("copys")[0] == "Escribir textos para anuncios"
    assert RM.tarea_de("mi tarea uuid " + str(uuid.uuid4()))[0].startswith("mi tarea")
    assert RM.soles(1500) == "S/ 1,500" and RM.soles("18.50") == "S/ 18.50"
