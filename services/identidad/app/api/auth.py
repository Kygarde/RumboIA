import ipaddress
import uuid

from fastapi import APIRouter, Depends, Request, Response, status

from app.core.config import config
from app.core.dependencias import auth_service, cualquier_rol
from app.schemas.auth import CuentaIn, EliminarCuentaIn, LoginIn, RegistroIn, UsuarioOut
from app.services.auth_service import AuthService
from rumbo_common.seguridad import COOKIE, DURACION, Identidad

router = APIRouter()


def _cid(request: Request) -> uuid.UUID:
    try:
        return uuid.UUID(request.state.correlation_id)
    except (AttributeError, ValueError):
        return uuid.uuid4()


def _out(u) -> UsuarioOut:
    return UsuarioOut(id=u.id, nombre=u.nombre, email=u.email, rol=u.rol)


@router.post("/auth/registro", status_code=status.HTTP_201_CREATED, response_model=UsuarioOut, tags=["identidad"])
def registrar(body: RegistroIn, request: Request, svc: AuthService = Depends(auth_service)):
    return _out(svc.registrar(body.nombre, body.email, body.password, body.rol, body.acepta_terminos, _cid(request)))


def ip_cliente(reenviada: str | None, host: str | None) -> str | None:
    """Primera IP de X-Forwarded-For o la del socket. Un valor que no es IP se guarda como None:
    la columna es INET y una cabecera inventada no debe tumbar el login con un 500."""
    for candidato in ((reenviada or "").split(",")[0].strip(), host):
        try:
            return str(ipaddress.ip_address(candidato)) if candidato else None
        except ValueError:
            continue
    return None


@router.post("/auth/login", response_model=UsuarioOut, tags=["identidad"])
def login(body: LoginIn, request: Request, response: Response, svc: AuthService = Depends(auth_service)):
    ip = ip_cliente(request.headers.get("X-Forwarded-For"), request.client.host if request.client else None)
    u, token, _ = svc.login(body.email, body.password, ip, request.headers.get("User-Agent"), _cid(request))
    response.set_cookie(COOKIE, token, max_age=int(DURACION.total_seconds()), httponly=True,
                        secure=config().cookie_secure, samesite="lax", path="/")
    return _out(u)


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT, tags=["identidad"])
def logout(response: Response, ident: Identidad = Depends(cualquier_rol), svc: AuthService = Depends(auth_service)):
    svc.logout(ident)
    response.delete_cookie(COOKIE, path="/")
    response.status_code = status.HTTP_204_NO_CONTENT
    return response


@router.get("/auth/me", response_model=UsuarioOut, tags=["identidad"])
def yo(ident: Identidad = Depends(cualquier_rol), svc: AuthService = Depends(auth_service)):
    return _out(svc.yo(ident))


@router.patch("/cuenta", response_model=UsuarioOut, tags=["identidad"])
def editar_cuenta(body: CuentaIn, ident: Identidad = Depends(cualquier_rol), svc: AuthService = Depends(auth_service)):
    return _out(svc.actualizar_nombre(ident, body.nombre))


@router.delete("/cuenta", status_code=status.HTTP_204_NO_CONTENT, tags=["identidad"])
def eliminar_cuenta(body: EliminarCuentaIn, request: Request, response: Response,
                    ident: Identidad = Depends(cualquier_rol), svc: AuthService = Depends(auth_service)):
    svc.eliminar_cuenta(ident, body.confirmacion_email, _cid(request))
    response.delete_cookie(COOKIE, path="/")
    response.status_code = status.HTTP_204_NO_CONTENT
    return response
