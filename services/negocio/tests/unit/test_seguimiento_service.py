"""Criterios de aceptación de HU-019 (un test por escenario Gherkin) y el consumo de PlanAprobado."""
import uuid
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

import pytest

from app.services import reglas_seguimiento as RS
from app.services.seguimiento_service import SeguimientoService
from rumbo_common.errores import ErrorDominio
from rumbo_common.eventos import Evento

from .conftest import identidad
from .dobles import SeguimientoMem

INICIO = date(2026, 12, 4)


@pytest.fixture
def seg(ctx):
    """Emprendedor con onboarding y catálogo, y un servicio de seguimiento con reloj controlado (10:00 en Lima)."""
    ctx.reloj = [datetime(2026, 12, 4, 15, 0, tzinfo=timezone.utc)]
    ctx.smem = SeguimientoMem(ctx.repo)
    ctx.ssvc = SeguimientoService(ctx.repo, ctx.smem, ctx.uow, ctx.pub, reloj=lambda: ctx.reloj[0])
    ctx.svc.guardar_perfil(ctx.yo, "Dulce Mía", "Los Olivos", "menos_1_anio", ["instagram"], ctx.cid)
    ctx.torta = ctx.svc.agregar_producto(ctx.yo, "Torta de chocolate", 38, 65, None, ctx.cid)
    ctx.negocio = ctx.repo.de_usuario(ctx.yo.usuario_id)
    return ctx


def aprobado(c, plan_id=None, pedidos=40, semanas=(17, 102, 85, 51), estrategia="combo navideño S/ 60", cuando=None, user=None):
    data = {"plan_id": str(plan_id or uuid.uuid4()), "negocio_id": str(c.negocio.id), "pedidos_meta": pedidos,
            "inicio": INICIO.isoformat(), "fin": (INICIO + timedelta(days=29)).isoformat(), "inversion_total": float(sum(semanas or (255,)))}
    if semanas is not None:
        data["inversion_por_semana"] = list(semanas)
    if estrategia:
        data["estrategia_principal"] = estrategia
    return Evento(type="PlanAprobado", producer="inteligencia", correlation_id=uuid.uuid4(), user_id=user or c.yo.usuario_id,
                  occurred_at=cuando or datetime.now(timezone.utc), data=data)


# ---------------------------------------------------------------- consumo de PlanAprobado
def test_plan_aprobado_crea_la_meta_e_idempotente(seg):
    ev = aprobado(seg)
    m = seg.ssvc.recibir_plan_aprobado(ev)
    assert m.pedidos_meta == 40 and m.inversion_por_semana == [17, 102, 85, 51] and m.estrategia_principal == "combo navideño S/ 60"
    assert seg.ssvc.recibir_plan_aprobado(ev) is None and len(seg.smem.metas) == 1


def test_reaprobar_tras_ajuste_actualiza_la_misma_meta(seg):
    pid = uuid.uuid4()
    seg.ssvc.recibir_plan_aprobado(aprobado(seg, pid, pedidos=40))
    seg.ssvc.recibir_plan_aprobado(aprobado(seg, pid, pedidos=30))
    assert len(seg.smem.metas) == 1 and seg.ssvc.seguimiento(seg.yo).meta.pedidos_meta == 30


def test_evento_de_otro_usuario_no_crea_meta(seg):
    assert seg.ssvc.recibir_plan_aprobado(aprobado(seg, user=uuid.uuid4())) is None and not seg.smem.metas


def test_evento_antiguo_sin_detalle_reparte_la_inversion(seg):
    m = seg.ssvc.recibir_plan_aprobado(aprobado(seg, semanas=None, estrategia=None))
    assert sum(m.inversion_por_semana) == m.inversion_total and m.estrategia_principal is None


# ---------------------------------------------------------------- HU-019
def test_hu019_sin_plan_aprobado(seg):
    for llamar in (lambda: seg.ssvc.seguimiento(seg.yo), lambda: seg.ssvc.registrar_venta(seg.yo, 65, None, None, seg.cid)):
        with pytest.raises(ErrorDominio) as e:
            llamar()
        assert e.value.status == 404 and e.value.codigo == "SEG-SIN-PLAN"


def test_hu019_esc1_registrar_venta_actualiza_kpi_y_grafico(seg):
    seg.ssvc.recibir_plan_aprobado(aprobado(seg))
    s = seg.ssvc.registrar_venta(seg.yo, 65, seg.torta.id, None, seg.cid)
    assert s.pedidos == 1 and s.ventas_total == Decimal("65.00") and s.avance_pct == 2.5
    assert s.serie[0] == {"semana": 1, "real": 1, "meta": 10} and s.serie[1]["real"] is None
    assert s.recientes[0].producto_nombre == "Torta de chocolate" and s.inversion_a_la_fecha == 17
    ev = seg.pub.eventos[-1]
    assert ev.type == "VentaRegistrada" and ev.data["monto"] == 65.0 and ev.data["avance_pct"] == 2.5
    s = seg.ssvc.registrar_venta(seg.yo, "18.50", None, None, seg.cid)
    assert s.pedidos == 2 and s.ventas_total == Decimal("83.50")


@pytest.mark.parametrize("monto", [0, -5, "0", "abc", "12.345", None])
def test_hu019_esc3_monto_invalido(seg, monto):
    seg.ssvc.recibir_plan_aprobado(aprobado(seg))
    with pytest.raises(ErrorDominio) as e:
        seg.ssvc.registrar_venta(seg.yo, monto, None, None, seg.cid)
    assert e.value.status == 422 and e.value.errores == [{"campo": "monto", "mensaje": "Ingresa un monto mayor a 0"}]


def test_hu019_esc2_sugerencia_de_refuerzo_en_la_semana_3(seg):
    seg.ssvc.recibir_plan_aprobado(aprobado(seg, pedidos=40))
    for _ in range(26):   # 26 de 40 = 65%, como la pantalla 19
        seg.ssvc.registrar_venta(seg.yo, 50, None, None, seg.cid)
    assert seg.ssvc.seguimiento(seg.yo).sugerencia is None                      # semana 1: todavía no
    seg.reloj[0] += timedelta(days=15)                                         # semana 3
    s = seg.ssvc.seguimiento(seg.yo)
    assert s.semana_actual == 3 and s.inversion_a_la_fecha == 204
    assert s.sugerencia == "Vas al 65% de tu meta. Refuerza «combo navideño S/ 60» esta semana."
    for _ in range(3):    # 29 de 40 = 72,5%: ya no se sugiere
        seg.ssvc.registrar_venta(seg.yo, 50, None, None, seg.cid)
    assert seg.ssvc.seguimiento(seg.yo).sugerencia is None


def test_hu019_venta_con_fecha_y_producto_ajeno(seg):
    seg.ssvc.recibir_plan_aprobado(aprobado(seg))
    seg.reloj[0] += timedelta(days=9)
    s = seg.ssvc.registrar_venta(seg.yo, 40, None, "2026-12-05", seg.cid)   # se registra en la semana 1
    assert s.serie[0]["real"] == 1 and s.serie[1]["real"] == 1
    for fecha in ("2026-12-01", "2026-12-30", "ayer"):
        with pytest.raises(ErrorDominio) as e:
            seg.ssvc.registrar_venta(seg.yo, 40, None, fecha, seg.cid)
        assert e.value.errores[0]["campo"] == "fecha"
    otro = identidad()
    seg.svc.guardar_perfil(otro, "Otro", "Lima", "menos_1_anio", ["instagram"], seg.cid)
    ajeno = seg.svc.agregar_producto(otro, "Pie", 10, 20, None, seg.cid)
    with pytest.raises(ErrorDominio) as e:
        seg.ssvc.registrar_venta(seg.yo, 40, ajeno.id, None, seg.cid)
    assert e.value.errores[0]["campo"] == "producto_id"


def test_hu019_cada_emprendedor_ve_solo_lo_suyo(seg):
    seg.ssvc.recibir_plan_aprobado(aprobado(seg))
    seg.ssvc.registrar_venta(seg.yo, 65, None, None, seg.cid)
    otro = identidad()
    seg.svc.guardar_perfil(otro, "Otro", "Lima", "menos_1_anio", ["instagram"], seg.cid)
    with pytest.raises(ErrorDominio) as e:
        seg.ssvc.seguimiento(otro)
    assert e.value.codigo == "SEG-SIN-PLAN"


# ---------------------------------------------------------------- reglas puras
def test_reglas_de_semana_y_meta():
    assert [RS.semana_de(INICIO + timedelta(days=d), INICIO) for d in (-3, 0, 6, 7, 20, 21, 40)] == [1, 1, 1, 2, 3, 4, 4]
    assert [RS.meta_acumulada(40, s) for s in (1, 2, 3, 4)] == [10, 20, 30, 40]
    assert [RS.meta_acumulada(21, s) for s in (1, 2, 3, 4)] == [5, 10, 16, 21]
    assert RS.avance_pct(0, 0) == 0.0
    assert RS.sugerencia(4, 50, None) == "Vas al 50% de tu meta. Refuerza la estrategia principal de tu plan esta semana."


def test_hu027_usuario_eliminado_da_de_baja_el_negocio_una_vez(seg):
    uid = seg.yo.usuario_id
    ev = Evento(type="UsuarioEliminado", producer="identidad", correlation_id=uuid.uuid4(), user_id=uid, data={"usuario_id": str(uid)})
    assert seg.ssvc.recibir_usuario_eliminado(ev) == 1
    assert seg.ssvc.recibir_usuario_eliminado(ev) == 0          # idempotente
    assert seg.repo.de_usuario(uid) is None


def test_hu027_cuenta_eliminada_no_revive_su_negocio(seg):
    uid = seg.yo.usuario_id
    ev = Evento(type="UsuarioEliminado", producer="identidad", correlation_id=uuid.uuid4(), user_id=uid, data={"usuario_id": str(uid)})
    seg.ssvc.recibir_usuario_eliminado(ev)
    with pytest.raises(ErrorDominio) as e:      # token aún no vencido: 404, no un negocio vacío nuevo
        seg.svc.estado(seg.yo)
    assert e.value.status == 404
