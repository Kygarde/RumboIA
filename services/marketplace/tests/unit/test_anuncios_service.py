"""HU-022, HU-023 y HU-024: anuncios, patrocinados, interacciones y moderación."""
import uuid
from datetime import timedelta
from decimal import Decimal

import pytest

from rumbo_common.errores import ErrorDominio

from .conftest import identidad


def _crear(c, enviar=True, **kw):
    d = dict(titulo="Fotos de producto profesionales", categoria="fotografia", distrito="Lima Norte", semanas=1, presupuesto=Decimal("50"))
    d.update(kw)
    return c.anu.crear(c.yo_aliado, d["titulo"], d["categoria"], d["distrito"], d["semanas"], d["presupuesto"], enviar, c.cid)


def test_QA_022_1_crear_queda_en_revision(ctx):
    x = _crear(ctx)
    assert x.estado == "en_revision" and x.presupuesto == Decimal("50.00")
    assert ctx.pub.eventos[-1].data == {"anuncio_id": str(x.id), "resultado": "enviado"}
    assert [a.id for a in ctx.anu.por_estado("en_revision")] == [x.id]


def test_QA_022_3_presupuesto_bajo_el_minimo(ctx):
    with pytest.raises(ErrorDominio) as e:
        _crear(ctx, semanas=2, presupuesto=Decimal("30"))
    assert e.value.status == 422 and "El mínimo es S/ 40 para 2 semanas" in e.value.errores[0]["mensaje"]
    assert ctx.repo.anu == {}


def test_minimo_vigente_desde_reglas(ctx):
    ctx.repo.reglas["anuncio_minimo_semanal"] = Decimal("25")
    with pytest.raises(ErrorDominio):
        _crear(ctx, presupuesto=Decimal("20"))


def test_borrador_y_envio(ctx):
    x = _crear(ctx, enviar=False)
    assert x.estado == "borrador" and ctx.pub.eventos == []
    assert ctx.anu.enviar_borrador(ctx.yo_aliado, x.id, ctx.cid).estado == "en_revision"
    with pytest.raises(ErrorDominio) as e:
        ctx.anu.enviar_borrador(identidad("aliado"), x.id, ctx.cid)
    assert e.value.status == 404


def test_QA_024_1_aprobar_activa_por_n_semanas_y_avisa_al_aliado(ctx):
    x = _crear(ctx, semanas=2, presupuesto=Decimal("40"))
    a = ctx.anu.aprobar(ctx.admin, x.id, ctx.cid)
    assert a.estado == "activo" and a.termina_at - a.inicia_at == timedelta(days=14)
    assert ctx.pub.eventos[-1].data["resultado"] == "aprobado"
    p = ctx.mkt.panel(ctx.yo_aliado)
    assert p.anuncio_activo.id == x.id and p.avisos == ["Tu anuncio «Fotos de producto profesionales» fue aprobado y ya se muestra."]
    with pytest.raises(ErrorDominio) as e:                       # ya no está en revisión
        ctx.anu.aprobar(ctx.admin, x.id, ctx.cid)
    assert e.value.status == 409


def test_QA_024_2_rechazo_exige_motivo(ctx):
    x = _crear(ctx)
    for motivo in (None, "  "):
        with pytest.raises(ErrorDominio) as e:
            ctx.anu.rechazar(ctx.admin, x.id, motivo, ctx.cid)
        assert e.value.errores[0]["mensaje"] == "Escribe el motivo del rechazo"
    r = ctx.anu.rechazar(ctx.admin, x.id, "La imagen no corresponde al servicio", ctx.cid)
    assert r.estado == "rechazado"
    assert "fue rechazado: La imagen no corresponde al servicio" in ctx.mkt.panel(ctx.yo_aliado).avisos[0]


def test_QA_023_patrocinados_de_mi_zona_y_etiquetados(ctx):
    x = _crear(ctx)
    assert ctx.anu.patrocinados(ctx.yo) == []                    # QA-023-3: sin anuncios activos, lista vacía
    ctx.anu.aprobar(ctx.admin, x.id, ctx.cid)
    assert [a.id for a in ctx.anu.patrocinados(ctx.yo)] == [x.id]
    # Un anuncio solo para Comas no llega a Los Olivos
    otro = ctx.anu.crear(ctx.yo_aliado, "Fotos en Comas", "fotografia", "Comas", 1, Decimal("20"), True, ctx.cid)
    ctx.anu.aprobar(ctx.admin, otro.id, ctx.cid)
    assert otro.id not in [a.id for a in ctx.anu.patrocinados(ctx.yo)]


def test_QA_023_2_impresion_y_clic_se_registran(ctx):
    x = _crear(ctx)
    with pytest.raises(ErrorDominio):                            # aún no está activo
        ctx.anu.interaccion(ctx.yo, x.id, "impresion", ctx.cid)
    ctx.anu.aprobar(ctx.admin, x.id, ctx.cid)
    ctx.anu.interaccion(ctx.yo, x.id, "impresion", ctx.cid)
    ctx.anu.interaccion(ctx.yo, x.id, "clic", ctx.cid)
    m = ctx.anu.mios(ctx.yo_aliado)[0]
    assert (m.impresiones, m.clics) == (1, 1)
    assert [e.data["tipo"] for e in ctx.pub.eventos if e.type == "AnuncioInteraccion"] == ["impresion", "clic"]


def test_aliado_desactivado_no_muestra_anuncios_y_vencido_finaliza(ctx):
    x = _crear(ctx)
    ctx.anu.aprobar(ctx.admin, x.id, ctx.cid)
    ctx.lumen.activo = False
    ctx.repo.guardar_aliado(ctx.lumen)
    assert ctx.anu.patrocinados(ctx.yo) == []
    ctx.reloj.avanzar(days=8)
    assert ctx.anu.mios(ctx.yo_aliado)[0].estado == "finalizado"
    with pytest.raises(ErrorDominio):
        ctx.anu.interaccion(ctx.yo, x.id, "clic", ctx.cid)


def test_admin_estado_invalido_y_anuncio_inexistente(ctx):
    with pytest.raises(ErrorDominio):
        ctx.anu.por_estado("pausado")
    with pytest.raises(ErrorDominio) as e:
        ctx.anu.aprobar(ctx.admin, uuid.uuid4(), ctx.cid)
    assert e.value.status == 404
