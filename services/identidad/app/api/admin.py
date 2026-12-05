"""HU-024 (identidad): listar usuarios y activarlos o desactivarlos. Solo admin (403 para otros roles)."""
import uuid

from fastapi import APIRouter, Depends, Query, Request

from app.api.auth import _cid
from app.core.dependencias import admin, admin_usuarios_service
from app.schemas.auth import UsuarioAdminOut, UsuarioEstadoIn
from app.services.admin_service import AdminUsuariosService
from rumbo_common.seguridad import Identidad

router = APIRouter(prefix="/admin/usuarios", tags=["admin"])


def _out(u) -> UsuarioAdminOut:
    return UsuarioAdminOut(id=u.id, nombre=u.nombre, rol=u.rol, estado=u.estado)


@router.get("", response_model=list[UsuarioAdminOut])
def listar(rol: str | None = Query(None), limite: int = Query(20, ge=1, le=100),
           _: Identidad = Depends(admin), svc: AdminUsuariosService = Depends(admin_usuarios_service)):
    return [_out(u) for u in svc.listar(rol, limite)]


@router.patch("/{usuario_id}", response_model=UsuarioAdminOut)
def cambiar_estado(usuario_id: uuid.UUID, body: UsuarioEstadoIn, request: Request, ident: Identidad = Depends(admin),
                   svc: AdminUsuariosService = Depends(admin_usuarios_service)):
    return _out(svc.cambiar_estado(ident, usuario_id, body.estado, _cid(request)))
