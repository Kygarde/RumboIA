import uuid
from datetime import datetime, timedelta, timezone

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from app.services.auth_service import AuthService
from rumbo_common.bus import PublicadorMemoria

from .dobles import HasherFalso, IntentosMem, SesionesMem, UoWFalsa, UsuariosMem


class Reloj:
    def __init__(self):
        self.t = datetime.now(timezone.utc)

    def __call__(self):
        return self.t

    def avanzar(self, **kw):
        self.t += timedelta(**kw)


@pytest.fixture(scope="session")
def llaves():
    k = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    priv = k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()).decode()
    pub = k.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo).decode()
    return priv, pub


@pytest.fixture
def ctx(llaves):
    class Ctx:
        pass
    c = Ctx()
    c.usuarios, c.sesiones, c.intentos = UsuariosMem(), SesionesMem(), IntentosMem()
    c.uow, c.pub, c.reloj = UoWFalsa(), PublicadorMemoria(), Reloj()
    c.pub_key = llaves[1]
    c.svc = AuthService(c.usuarios, c.sesiones, c.intentos, HasherFalso(), c.uow, c.pub, llaves[0], c.reloj)
    c.cid = uuid.uuid4()
    return c
