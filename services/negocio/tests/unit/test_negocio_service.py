"""Criterios de aceptación de HU-005 a HU-008 sobre la capa de servicios."""
import uuid
from decimal import Decimal

import pytest

from rumbo_common.errores import ErrorDominio

from .conftest import identidad

PERFIL = dict(nombre="Dulce Mía Repostería", distrito="Los Olivos", antiguedad="menos_1_anio", canales=["instagram", "whatsapp"])


def _campos(exc: pytest.ExceptionInfo) -> dict[str, str]:
    return {e["campo"]: e["mensaje"] for e in exc.value.errores}


def _hasta(c, paso: int, ident=None):
    ident = ident or c.yo
    if paso >= 1:
        c.svc.guardar_perfil(ident, **PERFIL, cid=c.cid)
    if paso >= 2:
        c.svc.agregar_producto(ident, "Torta de chocolate", 38, 65, None, c.cid)
    if paso >= 3:
        c.svc.guardar_finanzas(ident, 1500, 300, "primeras_ventas", c.cid)
    if paso >= 4:
        c.svc.guardar_zona(ident, -11.99, -77.07, 2, None, c.cid)


def _tipos(c):
    return [(e.type, e.data.get("paso")) for e in c.pub.eventos]


# ---------------------------------------------------------------- HU-005
def test_hu005_esc1_perfil_completo(ctx):
    n = ctx.svc.guardar_perfil(ctx.yo, **PERFIL, cid=ctx.cid)
    assert n.onboarding_paso == 1 and n.rubro == "reposteria" and n.canales == ["instagram", "whatsapp"]
    assert _tipos(ctx) == [("OnboardingPasoCompletado", 1)]
    assert ctx.pub.eventos[0].correlation_id == ctx.cid


@pytest.mark.parametrize("campo", ["nombre", "distrito"])
def test_hu005_esc2_obligatorios(ctx, campo):
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.guardar_perfil(ctx.yo, **{**PERFIL, campo: "  "}, cid=ctx.cid)
    assert e.value.status == 422 and _campos(e)[campo] == "Este dato es obligatorio"
    assert ctx.pub.eventos == []


def test_hu005_distrito_fuera_de_lima_y_canal_invalido(ctx):
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.guardar_perfil(ctx.yo, **{**PERFIL, "distrito": "Cusco", "canales": ["tiktok"]}, cid=ctx.cid)
    assert set(_campos(e)) == {"distrito", "canales"}


def test_hu005_esc3_retomar_conserva_datos(ctx):
    ctx.svc.guardar_perfil(ctx.yo, **PERFIL, cid=ctx.cid)
    est = ctx.svc.estado(ctx.yo)  # "vuelve a iniciar sesión": se lee desde el servidor
    assert est.negocio.onboarding_paso == 1 and est.negocio.nombre == PERFIL["nombre"] and est.productos == 0


def test_estado_inicial_crea_negocio_vacio_una_sola_vez(ctx):
    a, b = ctx.svc.estado(ctx.yo), ctx.svc.estado(ctx.yo)
    assert a.negocio.id == b.negocio.id and a.negocio.onboarding_paso == 0 and len(ctx.repo.negocios) == 1


def test_editar_perfil_no_repite_evento(ctx):
    _hasta(ctx, 2)
    ctx.svc.guardar_perfil(ctx.yo, **{**PERFIL, "nombre": "Dulce Mía"}, cid=ctx.cid)
    assert _tipos(ctx).count(("OnboardingPasoCompletado", 1)) == 1
    assert ctx.svc.estado(ctx.yo).negocio.onboarding_paso == 2  # no retrocede


# ---------------------------------------------------------------- HU-006
def test_hu006_esc1_margen_42_en_verde(ctx):
    _hasta(ctx, 1)
    p = ctx.svc.agregar_producto(ctx.yo, "Torta de chocolate", 38, 65, None, ctx.cid)
    assert p.margen_pct == Decimal("41.54") and round(p.margen_pct) == 42 and not p.a_perdida
    assert ("OnboardingPasoCompletado", 2) in _tipos(ctx)


def test_hu006_esc2_venta_a_perdida_se_guarda_con_advertencia(ctx):
    _hasta(ctx, 1)
    p = ctx.svc.agregar_producto(ctx.yo, "Alfajor", "20.00", "15.50", None, ctx.cid)
    assert p.a_perdida and p.margen_pct < 0


def test_hu006_esc3_catalogo_vacio_no_avanza(ctx):
    _hasta(ctx, 1)
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.guardar_finanzas(ctx.yo, 1500, 300, "primeras_ventas", ctx.cid)
    assert e.value.status == 409  # paso 2 no completado


def test_hu006_catalogo_vaciado_despues_no_avanza(ctx):
    _hasta(ctx, 2)
    pid = ctx.svc.productos(ctx.yo)[0].id
    ctx.svc.eliminar_producto(ctx.yo, pid)
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.guardar_finanzas(ctx.yo, 1500, 300, "primeras_ventas", ctx.cid)
    assert e.value.codigo == "ONB-SIN-PRODUCTOS" and e.value.detalle == "Agrega al menos 1 producto."


@pytest.mark.parametrize("costo,precio,campo", [(-1, 10, "costo"), ("abc", 10, "costo"), (5, 0, "precio"),
                                                (5, "10.555", "precio"), (5, None, "precio")])
def test_hu006_montos_invalidos(ctx, costo, precio, campo):
    _hasta(ctx, 1)
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.agregar_producto(ctx.yo, "X", costo, precio, None, ctx.cid)
    assert _campos(e)[campo] == "Ingresa un monto válido en soles"


def test_hu006_producto_sin_perfil_es_409(ctx):
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.agregar_producto(ctx.yo, "X", 1, 2, None, ctx.cid)
    assert e.value.status == 409 and e.value.codigo == "ONB-ORDEN"


def test_hu006_editar_y_eliminar_producto_propio(ctx):
    _hasta(ctx, 2)
    pid = ctx.svc.productos(ctx.yo)[0].id
    p = ctx.svc.editar_producto(ctx.yo, pid, "Torta", 40, 70, "https://img.rumbo.pe/t.jpg")
    assert p.precio == Decimal("70.00") and ctx.svc.productos(ctx.yo)[0].nombre == "Torta"
    ctx.svc.eliminar_producto(ctx.yo, pid)
    assert ctx.svc.productos(ctx.yo) == []


def test_qa003_2_idor_producto_de_otro_usuario_es_404(ctx):
    _hasta(ctx, 2)
    pid = ctx.svc.productos(ctx.yo)[0].id
    intruso = identidad()
    _hasta(ctx, 1, intruso)
    for accion in (lambda: ctx.svc.editar_producto(intruso, pid, "Hack", 1, 2, None),
                   lambda: ctx.svc.eliminar_producto(intruso, pid),
                   lambda: ctx.svc.editar_producto(intruso, uuid.uuid4(), "X", 1, 2, None)):
        with pytest.raises(ErrorDominio) as e:
            accion()
        assert e.value.status == 404  # mismo error que un id inexistente: no revela que existe
    assert ctx.svc.productos(ctx.yo)[0].nombre == "Torta de chocolate"
    assert ctx.svc.productos(intruso) == []


def test_hu006_foto_url_invalida(ctx):
    _hasta(ctx, 1)
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.agregar_producto(ctx.yo, "X", 1, 2, "javascript:alert(1)", ctx.cid)
    assert "foto_url" in _campos(e)


# ---------------------------------------------------------------- HU-007
def test_hu007_esc1_datos_validos(ctx):
    _hasta(ctx, 2)
    f = ctx.svc.guardar_finanzas(ctx.yo, "1500", "300", "primeras_ventas", ctx.cid)
    assert f.capital == Decimal("1500.00") and ("OnboardingPasoCompletado", 3) in _tipos(ctx)


def test_hu007_esc2_presupuesto_mayor_al_capital(ctx):
    _hasta(ctx, 2)
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.guardar_finanzas(ctx.yo, 300, 500, "primeras_ventas", ctx.cid)
    assert _campos(e) == {"presupuesto_mensual": "El presupuesto no puede superar tu capital"}


@pytest.mark.parametrize("capital", [-5, "mil", "1e400"])
def test_hu007_esc3_monto_invalido(ctx, capital):
    _hasta(ctx, 2)
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.guardar_finanzas(ctx.yo, capital, 100, "primeras_ventas", ctx.cid)
    assert _campos(e)["capital"] == "Ingresa un monto válido en soles"


def test_hu007_objetivo_invalido(ctx):
    _hasta(ctx, 2)
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.guardar_finanzas(ctx.yo, 100, 10, "hacerme_rico", ctx.cid)
    assert "objetivo" in _campos(e)


# ---------------------------------------------------------------- HU-008
def test_hu008_esc1_zona_definida_y_completar_publica_snapshot(ctx):
    _hasta(ctx, 3)
    z = ctx.svc.guardar_zona(ctx.yo, -11.991234567, -77.07, 2, None, ctx.cid)
    assert z.radio_km == Decimal("2.0") and z.lat == Decimal("-11.991235")
    analisis = ctx.svc.completar(ctx.yo, ctx.cid)
    ev = ctx.pub.eventos[-1]
    assert ev.type == "OnboardingCompletado" and ev.data["analisis_id"] == str(analisis)
    s = ev.data["snapshot"]
    assert s["productos"] == [{"nombre": "Torta de chocolate", "costo": 38.0, "precio": 65.0}]
    assert s["capital"] == 1500.0 and s["zona"]["radio_km"] == 2.0 and s["objetivo"] == "primeras_ventas"
    assert [t for t in _tipos(ctx) if t[0] == "OnboardingPasoCompletado"] == [("OnboardingPasoCompletado", i) for i in (1, 2, 3, 4)]
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.completar(ctx.yo, ctx.cid)
    assert e.value.codigo == "ONB-COMPLETADO"


@pytest.mark.parametrize("radio", [0.4, 10.1, "x", None])
def test_hu008_esc2_radio_fuera_de_rango(ctx, radio):
    _hasta(ctx, 3)
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.guardar_zona(ctx.yo, -12, -77, radio, None, ctx.cid)
    assert _campos(e)["radio_km"] == "El radio debe estar entre 0.5 y 10 km"


def test_hu008_esc3_mapa_no_disponible_usa_distrito(ctx):
    _hasta(ctx, 3)
    z = ctx.svc.guardar_zona(ctx.yo, None, None, "0.5", "San Miguel", ctx.cid)
    assert z.lat is None and z.distrito_respaldo == "San Miguel"
    ctx.svc.completar(ctx.yo, ctx.cid)
    assert ctx.pub.eventos[-1].data["snapshot"]["zona"] == {"lat": None, "lng": None, "radio_km": 0.5, "distrito_respaldo": "San Miguel"}


def test_hu008_sin_ubicacion_ni_distrito(ctx):
    _hasta(ctx, 3)
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.guardar_zona(ctx.yo, None, None, 2, None, ctx.cid)
    assert "distrito_respaldo" in _campos(e)


def test_completar_antes_de_tiempo_es_409(ctx):
    _hasta(ctx, 3)
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.completar(ctx.yo, ctx.cid)
    assert e.value.status == 409


def test_eventos_sin_datos_personales(ctx):
    _hasta(ctx, 4)
    ctx.svc.completar(ctx.yo, ctx.cid)
    for ev in ctx.pub.eventos:
        texto = ev.model_dump_json()
        assert "@" not in texto and ev.producer == "negocio" and ev.user_id == ctx.yo.usuario_id


# ---------------------------------------------------------------- HU-027 (Iteración 5)
def test_hu027_esc1_editar_negocio_publica_cambios_y_reanaliza(ctx):
    _hasta(ctx, 4)
    primero = ctx.svc.completar(ctx.yo, ctx.cid)
    ctx.pub.eventos.clear()
    ctx.svc.guardar_finanzas(ctx.yo, 2000, 300, "primeras_ventas", ctx.cid)          # cambia el capital
    ctx.svc.guardar_perfil(ctx.yo, **PERFIL, cid=ctx.cid)                            # sin cambios: no publica
    assert [(e.type, e.data.get("campos")) for e in ctx.pub.eventos] == [("NegocioActualizado", ["capital"])]
    nuevo = ctx.svc.reanalizar(ctx.yo, ctx.cid)
    ev = ctx.pub.eventos[-1]
    assert nuevo != primero and ev.type == "OnboardingCompletado" and ev.data["snapshot"]["capital"] == 2000.0


def test_hu027_reanalizar_sin_onboarding_completo_409(ctx):
    _hasta(ctx, 2)
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.reanalizar(ctx.yo, ctx.cid)
    assert e.value.codigo == "ONB-INCOMPLETO"


def test_hu027_durante_el_onboarding_no_publica_negocio_actualizado(ctx):
    _hasta(ctx, 3)
    ctx.svc.guardar_finanzas(ctx.yo, 1800, 300, "primeras_ventas", ctx.cid)
    assert "NegocioActualizado" not in [e.type for e in ctx.pub.eventos]
