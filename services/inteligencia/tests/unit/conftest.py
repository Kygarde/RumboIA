import uuid
from datetime import datetime, timezone

import pytest

from app.adapters.fuente_semilla import DatasetSemilla
from app.adapters.ia_fake import FakeAIProvider
from app.services.analisis_service import AnalisisService
from rumbo_common.bus import PublicadorMemoria
from rumbo_common.eventos import Evento
from rumbo_common.seguridad import Identidad

from app.services.megaprompt_service import MegapromptService
from app.services.plan_service import PlanService

from .dobles import PlanRepoMem, RepoMem, UoWFalsa


def identidad(uid=None, rol="emprendedor"):
    return Identidad(uid or uuid.uuid4(), rol, uuid.uuid4())


def snapshot(nombre="Dulce Mía", radio=2, lat=-11.991, lng=-77.072, distrito_respaldo=None, productos=None):
    return {
        "nombre": nombre, "rubro": "reposteria", "distrito": "Los Olivos", "antiguedad": "menos_1_anio",
        "canales": ["instagram", "whatsapp"],
        "productos": productos or [{"nombre": "Torta de chocolate", "costo": 38.0, "precio": 65.0},
                                   {"nombre": "Cheesecake de maracuyá", "costo": 30.0, "precio": 55.0},
                                   {"nombre": "Alfajores x12", "costo": 9.0, "precio": 18.0}],
        "capital": 1500.0, "presupuesto_mensual": 300.0, "objetivo": "primeras_ventas",
        "zona": {"lat": lat, "lng": lng, "radio_km": radio, "distrito_respaldo": distrito_respaldo},
    }


def evento(uid, snap, analisis_id=None):
    return Evento(type="OnboardingCompletado", producer="negocio", correlation_id=uuid.uuid4(), user_id=uid,
                  data={"negocio_id": str(uuid.uuid4()), "analisis_id": str(analisis_id or uuid.uuid4()), "snapshot": snap})


@pytest.fixture
def ctx():
    class Ctx:
        pass
    c = Ctx()
    c.repo, c.uow, c.pub = RepoMem(), UoWFalsa(), PublicadorMemoria()
    c.fuente, c.ia = DatasetSemilla(), FakeAIProvider()
    c.svc = AnalisisService(c.repo, c.uow, c.pub, c.fuente, c.ia)
    c.planes = PlanRepoMem()
    c.reloj = [datetime(2026, 12, 4, 15, 0, tzinfo=timezone.utc)]   # 10:00 en Lima
    c.psvc = PlanService(c.repo, c.planes, c.uow, c.pub, c.ia, reloj=lambda: c.reloj[0])
    c.msvc = MegapromptService(c.repo, c.planes, c.uow, c.pub, c.psvc, reloj=lambda: c.reloj[0])
    c.yo = identidad()
    c.cid = uuid.uuid4()

    def correr(snap=None, svc=None):
        aid = c.svc.recibir_onboarding(evento(c.yo.usuario_id, snap or snapshot()))
        return (svc or c.svc).ejecutar(aid, c.cid)
    c.correr = correr
    return c
