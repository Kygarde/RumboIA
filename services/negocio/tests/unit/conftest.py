import uuid

import pytest

from app.services.negocio_service import NegocioService
from rumbo_common.bus import PublicadorMemoria
from rumbo_common.seguridad import Identidad

from .dobles import RepoMem, UoWFalsa


def identidad(rol="emprendedor"):
    return Identidad(uuid.uuid4(), rol, uuid.uuid4())


@pytest.fixture
def ctx():
    class Ctx:
        pass
    c = Ctx()
    c.repo, c.uow, c.pub = RepoMem(), UoWFalsa(), PublicadorMemoria()
    c.svc = NegocioService(c.repo, c.uow, c.pub)
    c.yo, c.cid = identidad(), uuid.uuid4()
    return c
