import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from app.services.anuncios_service import AnunciosService
from app.services.entidades import Aliado, Cliente
from app.services.marketplace_service import MarketplaceService
from rumbo_common.bus import PublicadorMemoria
from rumbo_common.seguridad import Identidad

from .dobles import RepoMem, UoWFalsa


class Reloj:
    def __init__(self):
        self.t = datetime(2026, 12, 10, 15, tzinfo=timezone.utc)   # 10:00 en Lima

    def __call__(self):
        return self.t

    def avanzar(self, **kw):
        self.t += timedelta(**kw)


def identidad(rol, uid=None):
    return Identidad(uid or uuid.uuid4(), rol, uuid.uuid4())


@pytest.fixture
def ctx():
    class C:
        pass
    c = C()
    c.repo, c.uow, c.pub, c.reloj = RepoMem(), UoWFalsa(), PublicadorMemoria(), Reloj()
    c.mkt = MarketplaceService(c.repo, c.uow, c.pub, c.reloj)
    c.anu = AnunciosService(c.repo, c.uow, c.pub, c.reloj)
    c.cid = uuid.uuid4()
    # Estudio Lumen (aliado con cuenta) y un aliado de delivery sin cuenta
    c.yo_aliado = identidad("aliado")
    c.lumen = Aliado(id=uuid.uuid4(), usuario_id=c.yo_aliado.usuario_id, nombre_comercial="Estudio Lumen",
                     categoria="fotografia", distrito="Los Olivos", calificacion=Decimal("4.8"), precio_desde=Decimal("80"))
    c.moto = Aliado(id=uuid.uuid4(), usuario_id=uuid.uuid4(), nombre_comercial="Moto Express", categoria="delivery", distrito="Comas")
    c.repo.guardar_aliado(c.lumen)
    c.repo.guardar_aliado(c.moto)
    # Emprendedora con negocio en Los Olivos
    c.yo = identidad("emprendedor")
    c.negocio_id = uuid.uuid4()
    c.repo.guardar_cliente(Cliente(usuario_id=c.yo.usuario_id, negocio_id=c.negocio_id, nombre="Dulce Mía Repostería",
                                   distrito="Los Olivos", rubro="reposteria"))
    c.admin = identidad("admin")
    return c
