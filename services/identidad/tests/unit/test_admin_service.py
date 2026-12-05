"""HU-024 (identidad): el admin activa o desactiva usuarios."""
import uuid
from datetime import datetime, timezone

import pytest

from app.services.admin_service import AdminUsuariosService
from app.services.entidades import Sesion, Usuario
from rumbo_common.bus import PublicadorMemoria
from rumbo_common.errores import ErrorDominio
from rumbo_common.seguridad import Identidad

from .dobles import SesionesMem, UoWFalsa, UsuariosMem


def _u(rol="aliado", nombre="Estudio Lumen"):
    return Usuario(email=f"{uuid.uuid4().hex[:6]}@x.pe", password_hash="h", nombre=nombre, rol=rol,
                   acepto_terminos_at=datetime.now(timezone.utc))


@pytest.fixture
def adm():
    class C:
        pass
    c = C()
    c.usuarios, c.sesiones, c.uow, c.pub = UsuariosMem(), SesionesMem(), UoWFalsa(), PublicadorMemoria()
    c.svc = AdminUsuariosService(c.usuarios, c.sesiones, c.uow, c.pub)
    c.admin_u = _u("admin", "Admin")
    c.usuarios.agregar(c.admin_u)
    c.yo = Identidad(c.admin_u.id, "admin", uuid.uuid4())
    return c


def test_desactivar_aliado_revoca_sesiones_y_publica(adm):
    a = _u()
    adm.usuarios.agregar(a)
    adm.sesiones.agregar(Sesion(a.id, uuid.uuid4(), datetime.now(timezone.utc)))
    r = adm.svc.cambiar_estado(adm.yo, a.id, "bloqueado", uuid.uuid4())
    assert r.estado == "bloqueado"
    assert all(s.revocada_at for s in adm.sesiones.datos.values())
    ev = adm.pub.eventos[-1]
    assert ev.type == "UsuarioEstadoCambiado" and ev.data == {"usuario_id": str(a.id), "rol": "aliado", "estado": "bloqueado"}


def test_reactivar_limpia_el_bloqueo_temporal(adm):
    a = _u()
    a.estado, a.bloqueado_hasta = "bloqueado", datetime.now(timezone.utc)
    adm.usuarios.agregar(a)
    r = adm.svc.cambiar_estado(adm.yo, a.id, "activo", uuid.uuid4())
    assert r.estado == "activo" and r.bloqueado_hasta is None


def test_mismo_estado_no_publica(adm):
    a = _u()
    adm.usuarios.agregar(a)
    adm.svc.cambiar_estado(adm.yo, a.id, "activo", uuid.uuid4())
    assert adm.pub.eventos == []


def test_no_se_desactiva_un_admin(adm):
    with pytest.raises(ErrorDominio) as e:
        adm.svc.cambiar_estado(adm.yo, adm.admin_u.id, "bloqueado", uuid.uuid4())
    assert e.value.status == 409


def test_usuario_inexistente_o_eliminado_404(adm):
    a = _u()
    a.estado, a.deleted_at = "eliminado", datetime.now(timezone.utc)
    adm.usuarios.agregar(a)
    for uid in (uuid.uuid4(), a.id):
        with pytest.raises(ErrorDominio) as e:
            adm.svc.cambiar_estado(adm.yo, uid, "bloqueado", uuid.uuid4())
        assert e.value.status == 404


def test_estado_invalido_422(adm):
    with pytest.raises(ErrorDominio) as e:
        adm.svc.cambiar_estado(adm.yo, uuid.uuid4(), "eliminado", uuid.uuid4())
    assert e.value.status == 422


def test_listar_filtra_por_rol_y_oculta_eliminados(adm):
    a, e = _u(), _u("emprendedor", "Dulce Mía")
    borrado = _u("emprendedor", "Borrado")
    borrado.deleted_at = datetime.now(timezone.utc)
    for x in (a, e, borrado):
        adm.usuarios.agregar(x)
    assert [u.nombre for u in adm.svc.listar("emprendedor")] == ["Dulce Mía"]
    assert len(adm.svc.listar()) == 3
    with pytest.raises(ErrorDominio):
        adm.svc.listar("superusuario")


def test_bloqueado_no_puede_iniciar_sesion(ctx):
    u = ctx.svc.registrar("Ana", "ana@x.pe", "Clave1234", "aliado", True, ctx.cid)
    svc = AdminUsuariosService(ctx.usuarios, ctx.sesiones, ctx.uow, ctx.pub)
    svc.cambiar_estado(Identidad(uuid.uuid4(), "admin", uuid.uuid4()), u.id, "bloqueado", ctx.cid)
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.login("ana@x.pe", "Clave1234", None, None, ctx.cid)
    assert e.value.codigo == "AUTH-DIS"
