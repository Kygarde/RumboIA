"""Composición de dependencias (inyección en FastAPI y en el worker)."""
from collections.abc import Iterator
from functools import lru_cache

import redis
from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.adapters.fuente_semilla import DatasetSemilla
from app.adapters.ia_fake import FakeAIProvider
from app.core.config import config
from app.repositories.sql import AnalisisSQL, UoWSQL
from app.services.analisis_service import AnalisisService
from rumbo_common.bus import PublicadorRedis
from rumbo_common.fastapi_ext import dependencia_identidad, requiere


@lru_cache
def _fabrica() -> sessionmaker:
    motor = create_engine(config().database_url, pool_pre_ping=True, pool_size=5,
                          connect_args={"options": "-c search_path=inteligencia,public"})
    return sessionmaker(motor, expire_on_commit=False)


@lru_cache
def _publicador() -> PublicadorRedis:
    return PublicadorRedis(redis.Redis.from_url(config().redis_url))


@lru_cache
def _adaptadores():
    cfg = config()
    if cfg.ia_proveedor != "fake":
        # Vertex AI (Gemini Flash + grounding con Maps) se conecta cuando el PO cree el proyecto de GCP (TT-06)
        raise RuntimeError(f"IA_PROVEEDOR={cfg.ia_proveedor} aún no está disponible: usa 'fake'")
    return DatasetSemilla(cfg.ia_demora_etapa_s), FakeAIProvider(cfg.ia_demora_etapa_s)


def servicio(s: Session) -> AnalisisService:
    fuente, ia = _adaptadores()
    return AnalisisService(AnalisisSQL(s), UoWSQL(s), _publicador(), fuente, ia)


def sesion_bd() -> Iterator[Session]:
    s = _fabrica()()
    try:
        yield s
    finally:
        s.close()


def analisis_service(s: Session = Depends(sesion_bd)) -> AnalisisService:
    return servicio(s)


def ejecutar_en_segundo_plano(analisis_id, cid) -> None:
    """Corre el análisis con su propia sesión (la del request ya se cerró)."""
    s = _fabrica()()
    try:
        servicio(s).ejecutar(analisis_id, cid)
    finally:
        s.close()


identidad_actual = dependencia_identidad(config().clave_publica)
emprendedor = requiere(identidad_actual, "emprendedor")
