"""HU-025: panel de métricas con datos reales y sin datos."""
import uuid
from datetime import datetime, timedelta, timezone

from app.services.ingesta import a_fila
from app.services.metricas import FilaEvento, FilaRequest, a_csv, calcular, percentil
from rumbo_common.eventos import Evento

T0 = datetime(2026, 12, 1, 10, tzinfo=timezone.utc)


def ev(tipo, u, minutos=0, **data):
    return FilaEvento(tipo, u, T0 + timedelta(minutes=minutos), data)


def test_QA_025_3_sin_eventos_muestra_ceros_y_sin_errores():
    r = calcular([], [])
    assert all(k["valor"] is None and k["cumple"] is None for k in r["kpis"])
    assert all(p["usuarios"] == 0 for p in r["embudo"])


def test_QA_025_1_embudo_y_kpis_con_datos():
    a, b, c, d = "a", "b", "c", "d"
    eventos = [ev("UsuarioRegistrado", u, rol="emprendedor") for u in (a, b, c, d)] + [
        ev("UsuarioRegistrado", "x", rol="aliado"),          # los aliados no cuentan en A-01
        ev("OnboardingCompletado", a, 3), ev("OnboardingCompletado", b, 4), ev("OnboardingCompletado", c, 5),
        ev("PlanGenerado", a, 8), ev("PlanGenerado", b, 12), ev("PlanGenerado", a, 30),
        ev("PlanAprobado", a, 9), ev("MegapromptExportado", a, 10),
    ]
    reqs = [FilaRequest(200, ms, False) for ms in range(100, 2000, 100)] + [FilaRequest(503, 50, False),
                                                                            FilaRequest(200, 40000, True)]
    r = {k["id"]: k for k in calcular(eventos, reqs)["kpis"]}
    assert r["A-01"]["valor"] == 75.0 and r["A-01"]["cumple"] is True       # 3 de 4
    assert r["A-02"]["valor"] == 10.0 and r["A-02"]["cumple"] is True       # mediana de 8 y 12 min
    assert r["A-03"]["valor"] == 50.0 and r["A-03"]["cumple"] is False      # 1 de 2
    assert r["A-05"]["valor"] == 100.0
    assert r["A-09"]["valor"] == 1800.0                                     # la ruta de IA no cuenta
    assert r["A-11"]["valor"] == 4.8                                        # 1 de 21


def test_percentil_rango_mas_cercano():
    assert percentil(list(range(1, 101)), 0.95) == 95
    assert percentil([7], 0.95) == 7 and percentil([], 0.95) is None


def test_QA_025_2_exportar_csv():
    csv = a_csv(calcular([], []))
    assert csv.splitlines()[0] == "id,nombre,valor,meta,cumple" and len(csv.splitlines()) == 14  # cabecera + 13 KPI (A-10 y A-12 desde la 3B, A-04 desde la 3C, A-16 desde la 4A, A-07 y A-08 desde la 4B)


def test_ingesta_separa_requests_y_eventos():
    cid = uuid.uuid4()
    rq = Evento(type="RequestCompletado", producer="gateway", correlation_id=cid,
                data={"servicio": "identidad", "metodo": "POST", "ruta_plantilla": "/auth/login", "status": 200,
                      "duracion_ms": 120, "es_ruta_ia": False})
    assert a_fila(rq)[0] == "requests_log"
    uid = uuid.uuid4()
    reg = Evento(type="UsuarioRegistrado", producer="identidad", correlation_id=cid, user_id=uid,
                 data={"usuario_id": str(uid), "rol": "emprendedor", "nombre": "Ana"})
    tabla, fila = a_fila(reg)
    assert tabla == "eventos" and fila["rol"] == "emprendedor" and fila["usuario_id"] == uid


def test_a10_y_a12_desde_llamadas_ia():
    from datetime import datetime, timezone

    from app.services.metricas import FilaEvento, calcular
    t = datetime.now(timezone.utc)
    ev = [FilaEvento("LlamadaIARealizada", None, t, {"tipo": "diagnostico", "modelo": "fake", "duracion_ms": ms, "exito": ok})
          for ms, ok in [(1200, True), (2500, True), (900, False), (40000, True)]]
    r = {k["id"]: k for k in calcular(ev, [])["kpis"]}
    assert r["A-10"]["valor"] == 40.0 and r["A-10"]["cumple"] is True
    assert r["A-12"]["valor"] == 25.0 and r["A-12"]["cumple"] is False


def test_A04_ajustes_promedio_por_plan_aprobado():
    eventos = [
        ev("PlanGenerado", "a", 1, plan_id="p1", origen="generado"), ev("PlanGenerado", "a", 2, plan_id="p1", origen="ajustado"),
        ev("PlanGenerado", "a", 3, plan_id="p1", origen="ajustado"), ev("PlanGenerado", "a", 4, plan_id="p1", origen="regenerado"),
        ev("PlanAprobado", "a", 5, plan_id="p1"),
        ev("PlanGenerado", "b", 1, plan_id="p2", origen="generado"), ev("PlanAprobado", "b", 2, plan_id="p2"),
        ev("PlanGenerado", "c", 1, plan_id="p3", origen="ajustado"),   # no aprobado: no cuenta
    ]
    r = {k["id"]: k for k in calcular(eventos, [])["kpis"]}
    assert r["A-04"]["valor"] == 1.0 and r["A-04"]["cumple"] is True     # 2 ajustes / 2 planes aprobados


def test_A16_mediana_del_ultimo_avance_por_negocio():
    eventos = [ev("VentaRegistrada", "a", 1, negocio_id="n1", avance_pct=5.0), ev("VentaRegistrada", "a", 2, negocio_id="n1", avance_pct=10.0),
               ev("VentaRegistrada", "b", 1, negocio_id="n2", avance_pct=30.0), ev("VentaRegistrada", "c", 1, negocio_id="n3", avance_pct=50.0)]
    r = calcular(eventos, [])
    k = {x["id"]: x for x in r["kpis"]}
    assert k["A-16"]["valor"] == 30.0 and k["A-16"]["cumple"] is None          # mediana de 10, 30 y 50; informativo
    assert {"paso": "Megaprompt exportado", "usuarios": 0} in r["embudo"]


def test_A07_A08_comisiones_y_ctr_de_anuncios():
    eventos = [ev("TrabajoCerrado", "al", 1, comision_monto=15.0, monto=150.0),
               ev("TrabajoCerrado", "al", 2, comision_monto=8.5, monto=85.0)] + \
              [FilaEvento("AnuncioInteraccion", "e", T0, {"tipo": "impresion"}) for _ in range(40)] + \
              [FilaEvento("AnuncioInteraccion", "e", T0, {"tipo": "clic"})]
    r = calcular(eventos, [])
    k = {x["id"]: x for x in r["kpis"]}
    assert k["A-07"]["valor"] == 23.5 and k["A-07"]["cumple"] is None        # informativo
    assert k["A-08"]["valor"] == 2.5 and k["A-08"]["cumple"] is True          # 1 clic / 40 impresiones
    assert {"paso": "Aliado contratado", "usuarios": 1} in r["embudo"]
