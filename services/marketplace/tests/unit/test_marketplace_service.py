"""HU-020 y HU-021: cotizaciones, respuesta, cierre con comisión, panel del aliado y entrada por eventos."""
import uuid
from datetime import date
from decimal import Decimal

import pytest

from rumbo_common.errores import ErrorDominio
from rumbo_common.eventos import Evento

from .conftest import identidad


def _sol(c, **kw):
    datos = dict(detalle="Sesión de fotos para 8 productos", fecha_deseada=date(2026, 12, 15), presupuesto=Decimal("150"))
    datos.update(kw)
    return c.mkt.solicitar(c.yo, c.lumen.id, datos["detalle"], datos["fecha_deseada"], datos["presupuesto"], c.cid)


def test_QA_020_1_solicitar_cotizacion_queda_pendiente_y_publica(ctx):
    s = _sol(ctx)
    assert s.estado == "pendiente" and s.negocio_id == ctx.negocio_id and s.cliente_nombre == "Dulce Mía Repostería"
    assert [x.id for x in ctx.mkt.mis_solicitudes(ctx.yo_aliado)] == [s.id]          # el aliado la recibe
    ev = ctx.pub.eventos[-1]
    assert ev.type == "CotizacionSolicitada" and ev.data["negocio_id"] == str(ctx.negocio_id)
    assert set(ev.data) == {"solicitud_id", "aliado_id", "negocio_id"}                # sin datos personales


def test_QA_020_2_detalle_vacio_no_se_envia(ctx):
    with pytest.raises(ErrorDominio) as e:
        _sol(ctx, detalle="   ")
    assert e.value.status == 422 and e.value.errores[0]["mensaje"] == "Describe lo que necesitas"
    assert ctx.repo.sol == {} and ctx.pub.eventos == []


def test_QA_020_3_aliado_inactivo_409_y_fuera_del_listado(ctx):
    ctx.lumen.activo = False
    ctx.repo.guardar_aliado(ctx.lumen)
    with pytest.raises(ErrorDominio) as e:
        _sol(ctx)
    assert e.value.status == 409 and e.value.detalle == "Este aliado no está disponible"
    assert [a.nombre_comercial for a in ctx.mkt.buscar(None, None)] == ["Moto Express"]


def test_buscar_por_categoria_y_texto(ctx):
    assert [a.nombre_comercial for a in ctx.mkt.buscar("fotografia", None)] == ["Estudio Lumen"]
    assert [a.nombre_comercial for a in ctx.mkt.buscar(None, "moto")] == ["Moto Express"]
    with pytest.raises(ErrorDominio):
        ctx.mkt.buscar("joyeria", None)


def test_sin_negocio_no_puede_cotizar(ctx):
    otro = identidad("emprendedor")
    with pytest.raises(ErrorDominio) as e:
        ctx.mkt.solicitar(otro, ctx.lumen.id, "Fotos", None, None, ctx.cid)
    assert e.value.codigo == "MKT-SIN-NEGOCIO"


def test_QA_021_2_y_1_responder_aceptar_cerrar_con_comision(ctx):
    s = _sol(ctx)
    r = ctx.mkt.responder(ctx.yo_aliado, s.id, Decimal("140"), date(2026, 12, 15), "Incluye 8 fotos editadas")
    assert r.estado == "respondida"
    vista = ctx.mkt.solicitud(ctx.yo, s.id)                     # el emprendedor ve la respuesta
    assert vista.respuesta.precio == Decimal("140.00")
    with pytest.raises(ErrorDominio) as e:                       # no se cierra sin aceptar
        ctx.mkt.cerrar(ctx.yo_aliado, s.id, Decimal("150"), ctx.cid)
    assert e.value.status == 409
    ctx.mkt.aceptar(ctx.yo, s.id)
    c = ctx.mkt.cerrar(ctx.yo_aliado, s.id, Decimal("150"), ctx.cid)
    assert (c.monto, c.comision_pct, c.comision_monto) == (Decimal("150.00"), Decimal("10"), Decimal("15.00"))
    ev = ctx.pub.eventos[-1]
    assert ev.type == "TrabajoCerrado" and ev.data["comision_monto"] == 15.0
    assert ctx.mkt.solicitud(ctx.yo_aliado, s.id).estado == "cerrada"


def test_comision_usa_el_porcentaje_vigente(ctx):
    ctx.repo.reglas["comision_pct"] = Decimal("12")
    s = _sol(ctx)
    ctx.mkt.responder(ctx.yo_aliado, s.id, Decimal("100"), None, None)
    ctx.mkt.aceptar(ctx.yo, s.id)
    assert ctx.mkt.cerrar(ctx.yo_aliado, s.id, Decimal("100"), ctx.cid).comision_monto == Decimal("12.00")


def test_QA_021_3_solicitud_ajena_404(ctx):
    s = _sol(ctx)
    otro_aliado = identidad("aliado")
    ctx.repo.guardar_aliado(type(ctx.lumen)(id=uuid.uuid4(), usuario_id=otro_aliado.usuario_id, nombre_comercial="Otro",
                                            categoria="diseno", distrito="Comas"))
    for quien in (otro_aliado, identidad("emprendedor")):
        with pytest.raises(ErrorDominio) as e:
            ctx.mkt.solicitud(quien, s.id)
        assert e.value.status == 404
    with pytest.raises(ErrorDominio) as e:
        ctx.mkt.responder(otro_aliado, s.id, Decimal("10"), None, None)
    assert e.value.status == 404
    with pytest.raises(ErrorDominio) as e:                       # el emprendedor no responde ni cierra
        ctx.mkt.responder(ctx.yo, s.id, Decimal("10"), None, None)
    assert e.value.status == 404


def test_monto_y_precio_mayores_a_cero(ctx):
    s = _sol(ctx)
    with pytest.raises(ErrorDominio) as e:
        ctx.mkt.responder(ctx.yo_aliado, s.id, Decimal("0"), None, None)
    assert e.value.status == 422


def test_panel_del_aliado_cuenta_el_mes_en_lima(ctx):
    for monto in (Decimal("150"), Decimal("90")):
        s = _sol(ctx)
        ctx.mkt.responder(ctx.yo_aliado, s.id, monto, None, None)
        ctx.mkt.aceptar(ctx.yo, s.id)
        ctx.mkt.cerrar(ctx.yo_aliado, s.id, monto, ctx.cid)
    _sol(ctx)                                                    # una nueva pendiente
    p = ctx.mkt.panel(ctx.yo_aliado)
    assert (p.solicitudes_nuevas, p.trabajos_cerrados, p.ingresos_mes, p.comision_mes) == (1, 2, Decimal("240.00"), Decimal("24.00"))
    ctx.reloj.avanzar(days=25)                                   # 4 de enero: el mes cambió
    p = ctx.mkt.panel(ctx.yo_aliado)
    assert (p.trabajos_cerrados, p.ingresos_mes) == (2, Decimal("0.00"))


def test_panel_sin_perfil_404(ctx):
    with pytest.raises(ErrorDominio) as e:
        ctx.mkt.panel(identidad("aliado"))
    assert e.value.codigo == "MKT-SIN-PERFIL"


def _ev(tipo, data, user_id=None):
    return Evento(type=tipo, producer="identidad" if tipo.startswith("Usuario") else "negocio", correlation_id=uuid.uuid4(),
                  user_id=user_id, data=data)


def test_eventos_crean_aliado_cliente_y_son_idempotentes(ctx):
    uid = uuid.uuid4()
    ev = _ev("UsuarioRegistrado", {"usuario_id": str(uid), "rol": "aliado", "nombre": "Foto Nova"})
    assert ctx.mkt.recibir(ev) is True and ctx.mkt.recibir(ev) is False
    assert ctx.repo.aliado_de_usuario(uid).nombre_comercial == "Foto Nova"
    assert ctx.mkt.recibir(_ev("UsuarioRegistrado", {"usuario_id": str(uuid.uuid4()), "rol": "emprendedor", "nombre": "X"})) is False
    e = uuid.uuid4()
    ctx.mkt.recibir(_ev("OnboardingCompletado", {"negocio_id": str(uuid.uuid4()), "analisis_id": str(uuid.uuid4()),
                                                 "snapshot": {"nombre": "Tortas Rosa", "distrito": "Comas", "rubro": "reposteria"}}, e))
    assert ctx.repo.cliente(e).distrito == "Comas"


def test_desactivar_y_eliminar_aliado_por_evento(ctx):
    uid = str(ctx.yo_aliado.usuario_id)
    ctx.mkt.recibir(_ev("UsuarioEstadoCambiado", {"usuario_id": uid, "rol": "aliado", "estado": "bloqueado"}))
    assert ctx.repo.aliado(ctx.lumen.id).activo is False
    ctx.mkt.recibir(_ev("UsuarioEstadoCambiado", {"usuario_id": uid, "rol": "aliado", "estado": "activo"}))
    assert ctx.repo.aliado(ctx.lumen.id).activo is True
    ctx.mkt.recibir(_ev("UsuarioEliminado", {"usuario_id": str(ctx.yo.usuario_id)}))
    assert ctx.repo.cliente(ctx.yo.usuario_id) is None
