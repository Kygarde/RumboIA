"""Composición de dependencias (inyección en FastAPI y en el worker)."""
import logging
from collections.abc import Iterator
from functools import lru_cache

import redis
from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.adapters.fuente_semilla import DatasetSemilla
from app.adapters.ia_fake import FakeAIProvider
from app.core.config import config
from app.repositories.sql import AnalisisSQL, PlanSQL, UoWSQL
from app.services.analisis_service import AnalisisService
from app.services.megaprompt_service import MegapromptService
from app.services.plan_service import PlanService
from rumbo_common.bus import PublicadorRedis
from rumbo_common.fastapi_ext import dependencia_identidad, requiere

log = logging.getLogger("rumbo.inteligencia")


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


def plan_servicio(s: Session) -> PlanService:
    _, ia = _adaptadores()
    return PlanService(AnalisisSQL(s), PlanSQL(s), UoWSQL(s), _publicador(), ia)


def sesion_bd() -> Iterator[Session]:
    s = _fabrica()()
    try:
        yield s
    finally:
        s.close()


def analisis_service(s: Session = Depends(sesion_bd)) -> AnalisisService:
    return servicio(s)


def plan_service(s: Session = Depends(sesion_bd)) -> PlanService:
    return plan_servicio(s)


def megaprompt_service(s: Session = Depends(sesion_bd)) -> MegapromptService:
    return MegapromptService(AnalisisSQL(s), PlanSQL(s), UoWSQL(s), _publicador(), plan_servicio(s))


def analizar_y_planificar(s: Session, analisis_id, cid) -> None:
    """Análisis (4 etapas) y, si terminó con competidores, el plan inicial y las promociones (HU-013, HU-016)."""
    a = servicio(s).ejecutar(analisis_id, cid)
    if a is not None and a.estado == "completado" and a.competidores > 0:
        try:
            plan_servicio(s).generar_inicial(a.id, cid)
        except Exception:  # noqa: BLE001 - el análisis ya terminó; el plan se puede reintentar desde la pantalla 13
            log.exception("plan_inicial_fallido", extra={"analisis_id": str(a.id)})
            s.rollback()
            _liberar(s, analisis_id=a.id)


def ejecutar_en_segundo_plano(analisis_id, cid) -> None:
    """Corre el análisis con su propia sesión (la del request ya se cerró)."""
    s = _fabrica()()
    try:
        analizar_y_planificar(s, analisis_id, cid)
    finally:
        s.close()


def generar_inicial_en_segundo_plano(analisis_id, cid) -> None:
    s = _fabrica()()
    try:
        plan_servicio(s).generar_inicial(analisis_id, cid)
    except Exception:  # noqa: BLE001
        log.exception("plan_inicial_fallido", extra={"analisis_id": str(analisis_id)})
        s.rollback()
        _liberar(s, analisis_id=analisis_id)
    finally:
        s.close()


def generar_version_en_segundo_plano(plan_id, origen, ajustes, comentario, cid) -> None:
    s = _fabrica()()
    try:
        plan_servicio(s).ejecutar_generacion(plan_id, origen, list(ajustes or []), comentario, cid)
    except Exception:  # noqa: BLE001
        log.exception("plan_version_fallida", extra={"plan_id": str(plan_id)})
        s.rollback()
        _liberar(s, plan_id=plan_id)
    finally:
        s.close()


def _liberar(s: Session, plan_id=None, analisis_id=None) -> None:
    """Si algo inesperado corta la generación, el plan no queda «generando» para siempre: queda con error y se puede reintentar."""
    repo = PlanSQL(s)
    p = repo.plan_por_id(plan_id) if plan_id else repo.plan_de_analisis(analisis_id)
    if p is not None and p.generando_desde is not None:
        p.generando_desde, p.error_codigo = None, "PLN-500"
        repo.guardar_plan(p)
        s.commit()


identidad_actual = dependencia_identidad(config().clave_publica)
emprendedor = requiere(identidad_actual, "emprendedor")
