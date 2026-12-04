"""Criterios de aceptación de HU-013 a HU-016 sobre la capa de servicios (un test por escenario Gherkin)."""
import json
import uuid
from datetime import timedelta
from decimal import Decimal

import pytest

from app.adapters.ia_fake import FakeAIProvider
from app.services import reglas_plan as RP
from app.services.reglas import RespuestaInvalida
from app.services.entidades import Accion
from app.services.plan_service import PlanService
from rumbo_common.errores import ErrorDominio

from .conftest import identidad, snapshot
from .dobles import IAPlan


def _plan(ctx, snap=None):
    a = ctx.correr(snap)
    plan = ctx.psvc.generar_inicial(a.id, ctx.cid)
    return a, plan, ctx.psvc.version_actual(plan)


def _tipos(c):
    return [e.type for e in c.pub.eventos]


# ---------------------------------------------------------------- HU-013
def test_hu013_esc1_plan_generado_con_objetivo_3_estrategias_y_cronograma(ctx):
    a, plan, v = _plan(ctx)
    assert plan.estado == "borrador" and plan.version_actual == 1 and plan.generando_desde is None
    assert v.objetivo.startswith("Conseguir") and v.pedidos_meta > 0
    assert len(v.estrategias) == 3 and len({e.p for e in v.estrategias}) == 3
    assert {x.semana for x in v.acciones} <= {1, 2, 3, 4} and len(v.acciones) >= 6
    assert all(x.estrategia_id in {e.id for e in v.estrategias} for x in v.acciones)
    ev = [e for e in ctx.pub.eventos if e.type == "PlanGenerado"][-1]
    assert ev.data == {"plan_id": str(plan.id), "negocio_id": str(plan.negocio_id), "version": 1, "origen": "generado"}
    assert ctx.psvc.actual(ctx.yo).id == plan.id
    assert [ll.tipo for ll in ctx.repo.llamadas if ll.tipo in ("plan", "promociones")] == ["promociones", "plan"]


def test_hu013_idempotente_un_plan_por_analisis(ctx):
    a, plan, _ = _plan(ctx)
    assert ctx.psvc.generar_inicial(a.id, ctx.cid).id == plan.id
    assert len(ctx.planes.planes) == 1 and len(ctx.planes.versiones) == 1


def test_hu013_sin_competidores_no_hay_plan(ctx):
    a = ctx.correr(snapshot(radio=0.5))
    assert ctx.psvc.generar_inicial(a.id, ctx.cid) is None
    with pytest.raises(ErrorDominio) as e:
        ctx.psvc.actual(ctx.yo)
    assert e.value.status == 404 and e.value.codigo == "PLN-SIN"


def test_hu013_esc2_ninguna_accion_supera_el_presupuesto(ctx):
    _, _, v = _plan(ctx)                                   # capital 1500, presupuesto 300
    assert all(x.costo_estimado <= 300 for x in v.acciones)
    assert sum(x.costo_estimado for x in v.acciones) <= RP.limite_acciones(Decimal(300), set()) == 255


def test_hu013_esc2_la_ia_se_pasa_del_presupuesto_y_se_acota(ctx):
    base = FakeAIProvider()
    excesivo = {"objetivo": "Conseguir 30 pedidos en 30 días", "pedidos_meta": 30,
                "estrategias": [{"p": p, "descripcion": f"estrategia de {p}"} for p in ("producto", "precio", "plaza")],
                "acciones": [{"p": p, "descripcion": f"acción de {p} {s}", "semana": s, "costo_estimado": 400, "canal": "Anuncios"}
                             for p in ("producto", "precio", "plaza") for s in (1, 2)]}
    ctx.psvc = PlanService(ctx.repo, ctx.planes, ctx.uow, ctx.pub, IAPlan(base, "plan", [json.dumps(excesivo)]),
                           reloj=lambda: ctx.reloj[0])
    _, _, v = _plan(ctx)
    assert sum(x.costo_estimado for x in v.acciones) <= 255
    assert all(x.costo_estimado <= 300 for x in v.acciones)


def test_hu013_esc3_demora_se_marca_y_sigue_en_segundo_plano(ctx):
    a = ctx.correr()
    plan, generar = ctx.psvc.solicitar_inicial(ctx.yo, a.id)
    assert generar and plan.generando_desde is not None and not ctx.psvc.demorado(plan)
    ctx.reloj[0] += timedelta(seconds=61)
    assert ctx.psvc.demorado(ctx.psvc.actual(ctx.yo))
    plan = ctx.psvc.ejecutar_generacion(plan.id, "generado", [], None, ctx.cid)   # el proceso sigue y termina
    assert plan.version_actual == 1 and not ctx.psvc.demorado(plan)


def test_hu013_ia_invalida_dos_veces_deja_error_y_se_puede_reintentar(ctx):
    ctx.psvc = PlanService(ctx.repo, ctx.planes, ctx.uow, ctx.pub, IAPlan(FakeAIProvider(), "plan", ['{"objetivo": 1', "no es json"]),
                           reloj=lambda: ctx.reloj[0])
    a, plan, v = _plan(ctx)
    assert v is None and plan.version_actual == 0 and plan.error_codigo == "PLN-IA"
    assert sum(1 for ll in ctx.repo.llamadas if ll.tipo == "plan" and not ll.exito) == 2
    plan = ctx.psvc.solicitar_regeneracion(ctx.yo, plan.id)
    plan = ctx.psvc.ejecutar_generacion(plan.id, "generado", [], None, ctx.cid)
    assert plan.version_actual == 1 and plan.error_codigo is None


def test_post_planes_para_analisis_sin_plan_y_anti_idor(ctx):
    a = ctx.correr()
    otro = identidad()
    with pytest.raises(ErrorDominio) as e:
        ctx.psvc.solicitar_inicial(otro, a.id)
    assert e.value.status == 404
    plan, generar = ctx.psvc.solicitar_inicial(ctx.yo, None)
    assert generar and plan.analisis_id == a.id
    assert ctx.psvc.solicitar_inicial(ctx.yo, None) == (ctx.psvc.actual(ctx.yo), False)   # ya se está generando


def test_nuevo_analisis_archiva_el_plan_anterior(ctx):
    _, p1, _ = _plan(ctx)
    _, p2, _ = _plan(ctx)
    assert ctx.psvc.actual(ctx.yo).id == p2.id and ctx.planes.planes[p1.id].estado == "archivado"
    with pytest.raises(ErrorDominio) as e:
        ctx.psvc.aprobar(ctx.yo, p1.id, ctx.cid)
    assert e.value.status == 404


# ---------------------------------------------------------------- HU-014
def test_hu014_esc1_aprobar(ctx):
    _, plan, v = _plan(ctx)
    plan = ctx.psvc.aprobar(ctx.yo, plan.id, ctx.cid)
    assert plan.estado == "aprobado" and plan.aprobado_at is not None
    ev = ctx.pub.eventos[-1]
    assert ev.type == "PlanAprobado" and ev.data["pedidos_meta"] == v.pedidos_meta
    assert ev.data["inicio"] == "2026-12-04" and ev.data["fin"] == "2027-01-02"
    assert ev.data["inversion_total"] == float(v.inversion.monto_total)
    with pytest.raises(ErrorDominio) as e:
        ctx.psvc.aprobar(ctx.yo, plan.id, ctx.cid)
    assert e.value.status == 409


def test_hu014_esc2_ajustar_ferias_no_delivery(ctx):
    _, plan, v1 = _plan(ctx)
    assert any("delivery" in x.descripcion.lower() for x in v1.acciones)   # Los Olivos sin delivery: el plan lo propone
    plan = ctx.psvc.solicitar_ajuste(ctx.yo, plan.id, ["sin_delivery"], "Prefiero ferias, no delivery")
    assert plan.generando_desde is not None
    plan = ctx.psvc.ejecutar_generacion(plan.id, "ajustado", ["sin_delivery"], "Prefiero ferias, no delivery", ctx.cid)
    v2 = ctx.psvc.version_actual(plan)
    assert plan.version_actual == 2 and v2.origen == "ajustado" and "Prefiero ferias" in v2.motivo_ajuste
    textos = " ".join([e.descripcion for e in v2.estrategias] + [x.descripcion + x.canal for x in v2.acciones]).lower()
    assert "delivery" not in textos and "feria" in textos
    assert ctx.planes.version(plan.id, 1).objetivo == v1.objetivo   # la versión anterior se guarda


def test_hu014_ajustar_aprobado_vuelve_a_borrador(ctx):
    _, plan, _ = _plan(ctx)
    ctx.psvc.aprobar(ctx.yo, plan.id, ctx.cid)
    ctx.psvc.solicitar_ajuste(ctx.yo, plan.id, ["menos_presupuesto"], None)
    plan = ctx.psvc.ejecutar_generacion(plan.id, "ajustado", ["menos_presupuesto"], None, ctx.cid)
    v = ctx.psvc.version_actual(plan)
    assert plan.estado == "borrador" and plan.aprobado_at is None
    assert sum(x.costo_estimado for x in v.acciones) <= 153          # 255 × 60%


def test_hu014_ajustar_valida(ctx):
    _, plan, _ = _plan(ctx)
    for aj, com in (([], ""), (["volar"], None), ([], "x" * 501)):
        with pytest.raises(ErrorDominio) as e:
            ctx.psvc.solicitar_ajuste(ctx.yo, plan.id, aj, com)
        assert e.value.status == 422


def test_hu014_no_se_aprueba_mientras_genera(ctx):
    _, plan, _ = _plan(ctx)
    ctx.psvc.solicitar_regeneracion(ctx.yo, plan.id)
    with pytest.raises(ErrorDominio) as e:
        ctx.psvc.aprobar(ctx.yo, plan.id, ctx.cid)
    assert e.value.codigo == "PLN-GENERANDO"


def test_hu014_esc3_limite_de_5_regeneraciones_por_dia(ctx):
    _, plan, _ = _plan(ctx)
    assert ctx.psvc.restantes_hoy(plan) == 5
    for _ in range(5):
        ctx.psvc.solicitar_regeneracion(ctx.yo, plan.id)
        plan = ctx.psvc.ejecutar_generacion(plan.id, "regenerado", [], None, ctx.cid)
    assert plan.version_actual == 6 and ctx.psvc.restantes_hoy(plan) == 0
    for llamar in (lambda: ctx.psvc.solicitar_regeneracion(ctx.yo, plan.id),
                   lambda: ctx.psvc.solicitar_ajuste(ctx.yo, plan.id, ["mas_rapido"], None)):
        with pytest.raises(ErrorDominio) as e:
            llamar()
        assert e.value.status == 429 and e.value.detalle == "Llegaste al límite diario de regeneraciones"
    ctx.reloj[0] += timedelta(hours=14)       # 00:00 de Lima del día siguiente: se reinicia
    assert ctx.psvc.restantes_hoy(plan) == 5


def test_hu014_regenerar_cambia_la_redaccion(ctx):
    _, plan, v1 = _plan(ctx)
    ctx.psvc.solicitar_regeneracion(ctx.yo, plan.id)
    plan = ctx.psvc.ejecutar_generacion(plan.id, "regenerado", [], None, ctx.cid)
    v2 = ctx.psvc.version_actual(plan)
    assert [e.descripcion for e in v1.estrategias] != [e.descripcion for e in v2.estrategias]


def test_hu014_otro_objetivo_y_mas_rapido(ctx):
    _, plan, _ = _plan(ctx)
    ctx.psvc.solicitar_ajuste(ctx.yo, plan.id, ["otro_objetivo", "mas_rapido"], None)
    plan = ctx.psvc.ejecutar_generacion(plan.id, "ajustado", ["otro_objetivo", "mas_rapido"], None, ctx.cid)
    v = ctx.psvc.version_actual(plan)
    assert v.objetivo.startswith("Lograr que") and all(x.semana <= 2 for x in v.acciones)


# ---------------------------------------------------------------- HU-015
def test_hu015_esc1_recomendacion_con_reparto_y_retorno(ctx):
    _, plan, _ = _plan(ctx)
    v, semanas, tope, capital = ctx.psvc.inversion(ctx.yo, plan.id)
    inv = v.inversion
    assert inv.monto_total == sum(m for _, m in inv.distribucion) == Decimal("255.00")
    assert inv.pct_capital == Decimal("17.00") and tope == Decimal("300.00") and capital == 1500
    assert inv.retorno_min == Decimal("590.00") and inv.retorno_max == Decimal("820.00")
    assert len(semanas) == 4 and semanas == sorted(semanas)


@pytest.mark.parametrize("capital,presupuesto,esperado", [(500, 300, "100.00"), (1500, 300, "300.00"), (5000, 200, "200.00"),
                                                          (0, 100, "0.00"), (1000, 0, "0.00")])
def test_hu015_esc2_tope_por_capital_rn03(capital, presupuesto, esperado):
    assert RP.tope_inversion(capital, presupuesto) == Decimal(esperado)


def test_hu015_esc2_capital_500_nunca_supera_20_por_ciento(ctx):
    s = snapshot()
    s["capital"], s["presupuesto_mensual"] = 500.0, 300.0
    _, plan, v = _plan(ctx, s)
    assert v.inversion.monto_total <= 100 and v.inversion.pct_capital <= 20


def test_hu015_esc3_aviso_de_estimacion():
    assert RP.AVISO_RETORNO == "Estimación referencial. Ajusta según tus resultados reales."


def test_hu015_reglas_puras():
    acc = [Accion("a", 1, Decimal("100"), "Instagram", "precio"), Accion("b", 3, Decimal("50"), "Fotos", "producto"),
           Accion("c", 3, Decimal("0"), "WhatsApp", "plaza")]
    inv = RP.inversion(acc, 1000)
    assert inv.distribucion == [("Instagram", Decimal("100.00")), ("Fotos", Decimal("50.00"))] and inv.pct_capital == 15
    assert RP.acotar_costos(acc, Decimal("75"))[0].costo_estimado == 50
    assert RP.inversion([], 0).monto_total == 0 and RP.retorno_por_semana([], RP.inversion([], 0)) == [0, 0, 0, 0]


# ---------------------------------------------------------------- HU-016
def test_hu016_esc1_al_menos_3_promociones_con_porque_y_costo(ctx):
    a, plan, _ = _plan(ctx)
    promos, agregadas = ctx.psvc.promociones(ctx.yo, a.id)
    assert len(promos) >= 3 and not agregadas
    assert {p.tipo for p in promos} == {"precio", "temporada", "clientes_nuevos"}
    assert all(p.justificacion and Decimal(0) < p.costo_estimado <= 300 and p.basada_en_resenas for p in promos)
    assert any("★" in p.justificacion for p in promos)


def test_hu016_esc2_agregar_al_plan(ctx):
    a, plan, v = _plan(ctx)
    promo = ctx.psvc.promociones(ctx.yo, a.id)[0][0]
    ctx.psvc.agregar_promocion(ctx.yo, plan.id, promo.id, None)
    v2 = ctx.psvc.version_actual(plan)
    accion = next(x for x in v2.acciones if x.promocion_id == promo.id)
    assert accion.descripcion == f"Promoción: {promo.titulo}" and accion.p == "promocion" and 1 <= accion.semana <= 4
    assert v2.inversion.monto_total == v.inversion.monto_total + promo.costo_estimado
    assert ctx.psvc.promociones(ctx.yo, a.id)[1] == {promo.id}
    with pytest.raises(ErrorDominio) as e:
        ctx.psvc.agregar_promocion(ctx.yo, plan.id, promo.id, 2)
    assert e.value.codigo == "PLN-PROMO-REPETIDA"
    with pytest.raises(ErrorDominio) as e:
        ctx.psvc.agregar_promocion(ctx.yo, plan.id, uuid.uuid4(), 2)
    assert e.value.status == 404


def test_hu016_agregar_respeta_el_tope_y_se_conserva_al_regenerar(ctx):
    a, plan, _ = _plan(ctx)
    promos = ctx.psvc.promociones(ctx.yo, a.id)[0]
    agregada = None
    for p in promos:                                       # quedan S/ 45 libres (300 − 255)
        try:
            ctx.psvc.agregar_promocion(ctx.yo, plan.id, p.id, 3)
            agregada = agregada or p
        except ErrorDominio as e:
            assert e.status == 422 and "te quedan S/" in e.errores[0]["mensaje"]
    v = ctx.psvc.version_actual(plan)
    assert v.inversion.monto_total <= 300 and agregada is not None
    ctx.psvc.solicitar_regeneracion(ctx.yo, plan.id)
    plan = ctx.psvc.ejecutar_generacion(plan.id, "regenerado", [], None, ctx.cid)
    assert any(x.promocion_id == agregada.id for x in ctx.psvc.version_actual(plan).acciones)


def test_hu016_esc3_sin_resenas_en_la_zona(ctx):
    a, _, _ = _plan(ctx, snapshot(nombre="Dulce Mía #sin-resenas"))
    promos, _ = ctx.psvc.promociones(ctx.yo, a.id)
    assert len(promos) >= 3 and not any(p.basada_en_resenas for p in promos)
    assert not any("reseña" in (p.titulo + p.justificacion).lower() or "★" in p.justificacion for p in promos)


def test_hu016_promociones_anti_idor(ctx):
    a, _, _ = _plan(ctx)
    with pytest.raises(ErrorDominio) as e:
        ctx.psvc.promociones(identidad(), a.id)
    assert e.value.status == 404


# ---------------------------------------------------------------- reglas del comentario y validación
@pytest.mark.parametrize("texto,esperado", [
    ("Prefiero ferias, no delivery", {"ferias", "sin_delivery"}),
    ("Nada de delivery por ahora", {"sin_delivery"}),
    ("Quiero gastar menos presupuesto", {"menos_presupuesto"}),
    ("Lo necesito rápido", {"mas_rapido"}),
    ("Me gusta el delivery", set()),
    (None, set()),
])
def test_interpretar_comentario(texto, esperado):
    assert RP.interpretar_comentario(texto) == esperado


def test_leer_plan_rechaza_delivery_si_se_pidio_quitarlo():
    plan = {"objetivo": "Conseguir 20 pedidos en 30 días", "pedidos_meta": 20,
            "estrategias": [{"p": "producto", "descripcion": "algo de producto"}, {"p": "precio", "descripcion": "algo de precio"},
                            {"p": "plaza", "descripcion": "activar delivery en 2 km"}],
            "acciones": [{"p": "plaza", "descripcion": "Afiliarte a una app", "semana": 2, "costo_estimado": 10, "canal": "Delivery"}] * 3}
    assert RP.leer_plan("```json\n" + json.dumps(plan) + "\n```", set())[1] == 20
    with pytest.raises(RespuestaInvalida):
        RP.leer_plan(json.dumps(plan), {"sin_delivery"})
    plan["estrategias"][2]["p"] = "precio"
    with pytest.raises(RespuestaInvalida):
        RP.leer_plan(json.dumps(plan), set())
