"""Composición de dependencias por request (inyección en FastAPI)."""
from collections.abc import Iterator
from functools import lru_cache

import redis
from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import config
from app.repositories.sql import MarketplaceSQL, UoWSQL
from app.services.anuncios_service import AnunciosService
from app.services.marketplace_service import MarketplaceService
from rumbo_common.bus import PublicadorRedis
from rumbo_common.fastapi_ext import dependencia_identidad, requiere


@lru_cache
def _fabrica() -> sessionmaker:
    motor = create_engine(config().database_url, pool_pre_ping=True, pool_size=5,
                          connect_args={"options": "-c search_path=marketplace,public"})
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


def marketplace_de(s: Session) -> MarketplaceService:
    return MarketplaceService(MarketplaceSQL(s), UoWSQL(s), _publicador())


def marketplace_service(s: Session = Depends(sesion_bd)) -> MarketplaceService:
    return marketplace_de(s)


def anuncios_service(s: Session = Depends(sesion_bd)) -> AnunciosService:
    return AnunciosService(MarketplaceSQL(s), UoWSQL(s), _publicador())


# Solo valida firma y expiración del JWT (la revocación la consulta svc-identidad)
identidad_actual = dependencia_identidad(config().clave_publica)
cualquier_rol = requiere(identidad_actual)
emprendedor = requiere(identidad_actual, "emprendedor")
aliado = requiere(identidad_actual, "aliado")
emprendedor_o_aliado = requiere(identidad_actual, "emprendedor", "aliado")
admin = requiere(identidad_actual, "admin")
