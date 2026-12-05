"""Composición de dependencias por request (inyección en FastAPI)."""
from collections.abc import Iterator
from functools import lru_cache

import redis
from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.adapters.hasher import HasherArgon2
from app.core.config import config
from app.repositories.sql import IntentosSQL, SesionesSQL, UoWSQL, UsuariosSQL
from app.services.admin_service import AdminUsuariosService
from app.services.auth_service import AuthService
from rumbo_common.bus import PublicadorRedis
from rumbo_common.fastapi_ext import dependencia_identidad, requiere


@lru_cache
def _fabrica() -> sessionmaker:
    motor = create_engine(config().database_url, pool_pre_ping=True, pool_size=5,
                          connect_args={"options": "-c search_path=identidad,public"})
    return sessionmaker(motor, expire_on_commit=False)


@lru_cache
def _publicador() -> PublicadorRedis:
    return PublicadorRedis(redis.Redis.from_url(config().redis_url))


def sesion_bd() -> Iterator[Session]:
    s = _fabrica()()
    try:
        yield s
    finally:
        s.close()


def auth_service(s: Session = Depends(sesion_bd)) -> AuthService:
    return AuthService(UsuariosSQL(s), SesionesSQL(s), IntentosSQL(s), HasherArgon2(), UoWSQL(s), _publicador(),
                       config().clave_privada)


def admin_usuarios_service(s: Session = Depends(sesion_bd)) -> AdminUsuariosService:
    return AdminUsuariosService(UsuariosSQL(s), SesionesSQL(s), UoWSQL(s), _publicador())


def _revocada(jti) -> bool:
    s = _fabrica()()
    try:
        return SesionesSQL(s).por_jti(jti) is None or SesionesSQL(s).por_jti(jti).revocada_at is not None
    finally:
        s.close()


# svc-identidad sí consulta revocaciones (HU-004 esc. 2); los demás servicios solo validan firma y expiración
identidad_actual = dependencia_identidad(config().clave_publica, revocada=_revocada)
cualquier_rol = requiere(identidad_actual)
admin = requiere(identidad_actual, "admin")
