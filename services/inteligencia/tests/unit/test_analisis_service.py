"""Criterios de aceptación de HU-009 a HU-012 sobre la capa de servicios."""
import json
import uuid

import pytest

from app.services import reglas as R
from app.services.analisis_service import AnalisisService
from app.services.entidades import Competidor
from rumbo_common.errores import ErrorDominio

from .conftest import evento, identidad, snapshot
from .dobles import IAConRespuestas


def _tipos(c):
    return [e.type for e in c.pub.eventos]


# ---------------------------------------------------------------- HU-009
def test_hu009_esc1_escaneo_exitoso_con_etapas(ctx):
    a = ctx.correr()
    assert a.estado == "completado" and a.etapa == 4 and a.competidores == 14 and a.fuente == "dataset_semilla"
    assert len(ctx.repo.competidores(a.id)) == 14
    etapas = AnalisisService.etapas(a)
    assert [e["estado"] for e in etapas] == ["hecha"] * 4
    assert etapas[0]["detalle"] == "Competencia encontrada: 14 negocios"
    assert AnalisisService.progreso(a) == 100
    assert _tipos(ctx)[-1] == "AnalisisCompletado"
    fin = ctx.pub.eventos[-1].data
    assert fin["competidores"] == 14 and fin["fuente"] == "dataset_semilla"


def test_hu009_idempotente_ante_evento_repetido(ctx):
    ev = evento(ctx.yo.usuario_id, snapshot())
    assert ctx.svc.recibir_onboarding(ev) is not None
    assert ctx.svc.recibir_onboarding(ev) is None
    assert len(ctx.repo.analisis) == 1


def test_hu009_esc2_sin_competidores_y_ampliar_radio(ctx):
    a = ctx.correr(snapshot(radio=0.5))
    assert a.estado == "completado" and a.competidores == 0
    assert AnalisisService.etapas(a)[0]["detalle"] == "No encontramos competidores en 0,5 km"
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.posicionamiento(ctx.yo, a.id)
    assert e.value.codigo == "ANL-SIN-COMPETENCIA"
    nuevo = ctx.svc.ampliar(ctx.yo, a.id, 2)
    assert nuevo.id != a.id and nuevo.radio_km == 2 and nuevo.snapshot["zona"]["radio_km"] == 2.0
    nuevo = ctx.svc.ejecutar(nuevo.id, ctx.cid)
    assert nuevo.competidores == 14
    assert ctx.svc.actual(ctx.yo).id == nuevo.id


def test_hu009_ampliar_exige_radio_mayor(ctx):
    a = ctx.correr(snapshot(radio=2))
    for r in (1, 2, 12, "x"):
        with pytest.raises(ErrorDominio) as e:
            ctx.svc.ampliar(ctx.yo, a.id, r)
        assert e.value.status == 422


def test_hu009_esc3_fallo_de_fuente_y_reintentar(ctx):
    a = ctx.correr(snapshot(nombre="Dulce Mía #falla-fuente"))
    assert a.estado == "fallido" and a.error_codigo == "ANL-504"
    assert _tipos(ctx)[-1] == "AnalisisFallido"
    assert ctx.repo.por_id(a.id).snapshot["capital"] == 1500.0  # los datos del onboarding siguen guardados
    a = ctx.svc.reintentar(ctx.yo, a.id)
    assert a.estado == "pendiente" and a.etapa == 0
    a = ctx.svc.ejecutar(a.id, ctx.cid)
    assert a.estado == "completado" and a.intentos == 2


def test_reintentar_solo_si_fallo(ctx):
    a = ctx.correr()
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.reintentar(ctx.yo, a.id)
    assert e.value.status == 409


def test_progreso_por_etapas():
    from app.services.entidades import Analisis
    a = Analisis(uuid.uuid4(), uuid.uuid4(), uuid.uuid4(), 2, {}, estado="analizando", etapa=2, competidores=14)
    estados = [e["estado"] for e in AnalisisService.etapas(a)]
    assert estados == ["hecha", "hecha", "en_curso", "pendiente"] and AnalisisService.progreso(a) == 60


def test_distrito_de_respaldo_usa_su_centro(ctx):
    a = ctx.correr(snapshot(lat=None, lng=None, distrito_respaldo="Miraflores"))
    assert a.estado == "completado" and a.competidores == 14
    c = ctx.repo.competidores(a.id)[0]
    assert R.distancia_km(R.CENTROS["Miraflores"], (c.lat, c.lng)) <= 2.01


# ---------------------------------------------------------------- HU-010
def test_hu010_esc1_radar_con_amenazas(ctx):
    a = ctx.correr()
    cs = ctx.svc.competidores(ctx.yo, a.id, None)
    assert len(cs) == 14 and {c.amenaza for c in cs} <= {"alta", "media", "baja"}
    assert all(c.distancia_km <= 2.0 for c in cs)
    orden = [{"alta": 0, "media": 1, "baja": 2}[c.amenaza] for c in cs]
    assert orden == sorted(orden)


def test_hu010_esc2_filtro_por_amenaza(ctx):
    a = ctx.correr()
    altas = ctx.svc.competidores(ctx.yo, a.id, "alta")
    assert altas and all(c.amenaza == "alta" for c in altas)
    with pytest.raises(ErrorDominio):
        ctx.svc.competidores(ctx.yo, a.id, "extrema")


def test_hu010_esc3_sin_analisis(ctx):
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.actual(ctx.yo)
    assert e.value.status == 404 and e.value.codigo == "ANL-SIN"


def test_amenaza_regla():
    cerca_igual = Competidor("A", 0, 0, 0.2, 60, 4.8, 100)
    lejos_caro = Competidor("B", 0, 0, 1.9, 120, 3.2, 10)
    assert R.amenaza(cerca_igual, 2, 60) == "alta" and R.amenaza(lejos_caro, 2, 60) == "baja"


def test_idor_analisis_de_otro_usuario_es_404(ctx):
    a = ctx.correr()
    intruso = identidad()
    for accion in (lambda: ctx.svc.estado(intruso, a.id), lambda: ctx.svc.competidores(intruso, a.id, None),
                   lambda: ctx.svc.posicionamiento(intruso, a.id), lambda: ctx.svc.diagnostico(intruso, a.id),
                   lambda: ctx.svc.ampliar(intruso, a.id, 5), lambda: ctx.svc.estado(intruso, uuid.uuid4())):
        with pytest.raises(ErrorDominio) as e:
            accion()
        assert e.value.status == 404


# ---------------------------------------------------------------- HU-011
def test_hu011_esc1_y_esc2_posicionamiento_con_lectura(ctx):
    a = ctx.correr()
    p = ctx.svc.posicionamiento(ctx.yo, a.id)
    assert p.cuadrante in ("premium", "valor", "economico", "riesgo") and 0 <= p.x_precio <= 100
    assert p.cuadrante == R.cuadrante(p.x_precio, p.y_calidad)
    assert not p.es_referencial and len(p.competidores) >= 3
    frases = [f for f in p.lectura.split(". ") if f]
    assert 2 <= len(frases) <= 3 and "S/" in p.lectura


def test_hu011_esc3_datos_insuficientes_es_referencial():
    cs = [Competidor("A", 0, 0, 0.5, 50, 4.5, 10), Competidor("B", 0, 0, 0.7, None, 4.0, 10)]
    pos = R.calcular_posicion(55, cs)
    assert pos["es_referencial"] is True


def test_cuadrantes():
    assert R.cuadrante(70, 70) == "premium" and R.cuadrante(30, 70) == "valor"
    assert R.cuadrante(30, 30) == "economico" and R.cuadrante(70, 30) == "riesgo"


# ---------------------------------------------------------------- HU-012
def test_hu012_esc1_y_esc2_cuatro_p_con_evidencia(ctx):
    a = ctx.correr()
    d = ctx.svc.diagnostico(ctx.yo, a.id)
    assert [x.p for x in d] == ["producto", "precio", "plaza", "promocion"]
    assert all(0 <= x.puntaje <= 10 and x.hallazgos for x in d)
    precio = d[1].hallazgos[0]
    assert "%" in precio.texto and "S/" in precio.evidencia  # cita el dato comparado


def test_hu012_esc3_json_invalido_reintenta_una_vez_y_luego_sirve(ctx):
    valido = json.dumps(ctx.ia._diagnostico({"productos": [], "canales": []}))
    ia = IAConRespuestas(ctx.ia, ["no es json", valido])
    svc = AnalisisService(ctx.repo, ctx.uow, ctx.pub, ctx.fuente, ia)
    a = ctx.correr(svc=svc)
    assert a.estado == "completado"
    diag = [ll for ll in ctx.repo.llamadas if ll.tipo == "diagnostico"]
    assert [ll.exito for ll in diag] == [False, True]


def test_hu012_esc3_dos_fallos_marcan_error_y_registran(ctx):
    ia = IAConRespuestas(ctx.ia, ['{"producto": 1}', RuntimeError("timeout")])
    svc = AnalisisService(ctx.repo, ctx.uow, ctx.pub, ctx.fuente, ia)
    a = ctx.correr(svc=svc)
    assert a.estado == "fallido" and a.error_codigo == "ANL-IA"
    fallidas = [e for e in ctx.pub.eventos if e.type == "LlamadaIARealizada" and not e.data["exito"]]
    assert len(fallidas) == 2 and _tipos(ctx)[-1] == "AnalisisFallido"


def test_hu012_marca_de_qa_falla_ia_y_reintento_funciona(ctx):
    a = ctx.correr(snapshot(nombre="Dulce Mía #falla-ia"))
    assert a.estado == "fallido" and a.error_codigo == "ANL-IA"
    ctx.svc.reintentar(ctx.yo, a.id)
    assert ctx.svc.ejecutar(a.id, ctx.cid).estado == "completado"


@pytest.mark.parametrize("texto", [
    "```json\n" + json.dumps({p: {"puntaje": 5, "hallazgos": [{"texto": "abc", "evidencia": "def"}]}
                              for p in ("producto", "precio", "plaza", "promocion")}) + "\n```",
])
def test_leer_diagnostico_acepta_bloque_markdown(texto):
    assert len(R.leer_diagnostico(texto)) == 4


@pytest.mark.parametrize("malo", [
    "{}", "[]", '{"producto": {"puntaje": 11, "hallazgos": [{"texto": "abc", "evidencia": "def"}]}}',
    json.dumps({p: {"puntaje": 5, "hallazgos": []} for p in ("producto", "precio", "plaza", "promocion")}),
    json.dumps({p: {"puntaje": 5.5, "hallazgos": [{"texto": "abc", "evidencia": "def"}]} for p in ("producto", "precio", "plaza", "promocion")}),
])
def test_leer_diagnostico_rechaza_formatos_invalidos(malo):
    with pytest.raises(R.RespuestaInvalida):
        R.leer_diagnostico(malo)


# ---------------------------------------------------------------- telemetría (A-10, A-12) y privacidad
def test_cada_llamada_publica_evento_sin_datos_personales(ctx):
    ctx.correr()
    llamadas = [e for e in ctx.pub.eventos if e.type == "LlamadaIARealizada"]
    assert [e.data["tipo"] for e in llamadas] == ["escaneo", "posicionamiento", "diagnostico"]
    assert all(e.producer == "inteligencia" and e.user_id == ctx.yo.usuario_id for e in ctx.pub.eventos)
    assert all("@" not in e.model_dump_json() for e in ctx.pub.eventos)


def test_hu027_usuario_eliminado_borra_sus_analisis_una_vez(ctx):
    from rumbo_common.eventos import Evento as Ev
    uid = uuid.uuid4()
    for _ in range(2):
        ctx.svc.recibir_onboarding(Ev(type="OnboardingCompletado", producer="negocio", correlation_id=uuid.uuid4(), user_id=uid,
                                      data={"negocio_id": str(uuid.uuid4()), "analisis_id": str(uuid.uuid4()),
                                            "snapshot": {"zona": {"radio_km": 2}}}))
    ev = Ev(type="UsuarioEliminado", producer="identidad", correlation_id=uuid.uuid4(), user_id=uid, data={"usuario_id": str(uid)})
    assert ctx.svc.recibir_usuario_eliminado(ev) == 2
    assert ctx.svc.recibir_usuario_eliminado(ev) == 0
    assert ctx.repo.ultimo_de_usuario(uid) is None
