from datetime import date, datetime, time, timedelta, timezone
from functools import lru_cache

from fastapi import APIRouter, Depends, Query
from fastapi.responses import PlainTextResponse
from sqlalchemy import create_engine

from app.core.config import config
from app.repositories.sql import leer
from app.services.metricas import a_csv, calcular
from rumbo_common.fastapi_ext import dependencia_identidad, requiere
from rumbo_common.seguridad import Identidad

router = APIRouter(tags=["telemetria"])
solo_admin = requiere(dependencia_identidad(config().clave_publica), "admin")  # HU-003 esc. 3


@lru_cache
def _motor():
    return create_engine(config().database_url, pool_pre_ping=True)


def _rango(desde: date | None, hasta: date | None) -> tuple[datetime, datetime]:
    hoy = datetime.now(timezone.utc).date()
    hasta = hasta or hoy
    desde = desde or hasta - timedelta(days=30)
    return (datetime.combine(desde, time.min, timezone.utc), datetime.combine(hasta + timedelta(days=1), time.min, timezone.utc))


def _calcular(desde, hasta):
    d, h = _rango(desde, hasta)
    with _motor().connect() as c:
        eventos, requests = leer(c, d, h)
    return {"desde": d.date().isoformat(), "hasta": (h - timedelta(days=1)).date().isoformat(), **calcular(eventos, requests)}


@router.get("/admin/metricas")
def metricas(desde: date | None = Query(None), hasta: date | None = Query(None), _: Identidad = Depends(solo_admin)):
    return _calcular(desde, hasta)


@router.get("/admin/metricas.csv", response_class=PlainTextResponse)
def metricas_csv(desde: date | None = Query(None), hasta: date | None = Query(None), _: Identidad = Depends(solo_admin)):
    r = _calcular(desde, hasta)
    return PlainTextResponse(a_csv(r), media_type="text/csv",
                             headers={"Content-Disposition": f'attachment; filename="metricas_{r["desde"]}_{r["hasta"]}.csv"'})
