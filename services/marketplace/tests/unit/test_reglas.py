"""RN-01, RN-02 y RN-05 como funciones puras."""
import uuid
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from app.services import reglas as R
from app.services.entidades import Anuncio

T = datetime(2026, 12, 10, 15, tzinfo=timezone.utc)


def test_rn01_comision_10_por_ciento_redondeada():
    assert R.comision(Decimal("150")) == Decimal("15.00")
    assert R.comision(Decimal("85.55")) == Decimal("8.56")
    assert R.comision(Decimal("100"), Decimal("12.5")) == Decimal("12.50")


def test_rn02_minimo_por_semanas_y_mensaje():
    assert R.minimo_anuncio(1) == Decimal("20.00") and R.minimo_anuncio(3) == Decimal("60.00")
    err = R.errores_anuncio("Fotos de producto", "fotografia", "Lima Norte", 3, Decimal("50"))
    assert err == [{"campo": "presupuesto", "mensaje": "El mínimo es S/ 60 para 3 semanas (S/ 20 por semana)"}]
    assert R.errores_anuncio("Fotos de producto", "fotografia", "Lima Norte", 1, Decimal("50")) == []


def test_errores_anuncio_y_solicitud():
    campos = {e["campo"] for e in R.errores_anuncio("x", "joyeria", " ", 9, Decimal("999"))}
    assert campos == {"titulo", "categoria", "distrito", "semanas"}
    hoy = date(2026, 12, 10)
    assert R.errores_solicitud("  ", None, None, hoy) == [{"campo": "detalle", "mensaje": "Describe lo que necesitas"}]
    assert {e["campo"] for e in R.errores_solicitud("Fotos", date(2026, 12, 1), Decimal("-1"), hoy)} == {"fecha_deseada", "presupuesto"}


def _a(distrito, imp=0, aliado=None, dias=0, estado="activo"):
    ini = T - timedelta(days=1 + dias)
    return Anuncio(aliado_id=aliado or uuid.uuid4(), titulo="t", categoria="fotografia", distrito=distrito, semanas=1,
                   presupuesto=Decimal("20"), estado=estado, inicia_at=ini, termina_at=ini + timedelta(days=7), impresiones=imp)


def test_rn02_rn05_maximo_dos_de_la_zona_y_rotacion():
    misma = uuid.uuid4()
    c = [_a("Los Olivos", 50), _a("Lima Norte", 3), _a("Comas", 0), _a("Los Olivos", 10, misma), _a("Los Olivos", 1, misma),
         _a("Los Olivos", 0, estado="en_revision"), _a("Los Olivos", 0, dias=10)]      # vencido
    elegidos = R.elegir_patrocinados(c, "los olivos", T)
    assert len(elegidos) == 2
    assert [x.impresiones for x in elegidos] == [1, 3]          # rota: menos impresiones primero; un aliado ocupa 1 lugar
    assert R.elegir_patrocinados(c, None, T)[0].distrito == "Lima Norte"   # sin negocio: solo los de zona amplia
    assert R.elegir_patrocinados([], "Los Olivos", T) == []
