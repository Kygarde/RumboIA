"""Composición de dependencias por request (inyección en FastAPI)."""
from collections.abc import Iterator
from functools import lru_cache

import redis
from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import config
from app.repositories.sql import NegocioSQL, SeguimientoSQL, UoWSQL
from app.services.negocio_service import NegocioService
from app.services.seguimiento_service import SeguimientoService
from rumbo_common.bus import PublicadorRedis
from rumbo_common.fastapi_ext import dependencia_identidad, requiere


@lru_cache
def _fabrica() -> sessionmaker:
    motor = create_engine(config().database_url, pool_pre_ping=True, pool_size=5,
                          connect_args={"options": "-c search_path=negocio,public"})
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


def negocio_service(s: Session = Depends(sesion_bd)) -> NegocioService:
    return NegocioService(NegocioSQL(s), UoWSQL(s), _publicador())


def seguimiento_de(s: Session) -> SeguimientoService:
    return SeguimientoService(NegocioSQL(s), SeguimientoSQL(s), UoWSQL(s), _publicador())


def seguimiento_service(s: Session = Depends(sesion_bd)) -> SeguimientoService:
    return seguimiento_de(s)


# Solo valida firma y expiración del JWT (la revocación la consulta svc-identidad; ADR de sesiones)
identidad_actual = dependencia_identidad(config().clave_publica)
emprendedor = requiere(identidad_actual, "emprendedor")
