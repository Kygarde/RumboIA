"""HU-020 y HU-021: aliados, solicitudes de cotización y panel del aliado."""
import uuid
from decimal import Decimal

from fastapi import APIRouter, Depends, Query, Request, status

from app.api.mapeo import aliado_out, anuncio_out, solicitud_out
from app.core.dependencias import aliado, anuncios_service, cualquier_rol, emprendedor, emprendedor_o_aliado, marketplace_service
from app.schemas.marketplace import (AliadoOut, CierreIn, CierreOut, PanelOut, RespuestaIn, SolicitudIn, SolicitudOut)
from app.services.anuncios_service import AnunciosService
from app.services.marketplace_service import MarketplaceService
from rumbo_common.seguridad import Identidad

router = APIRouter(tags=["marketplace"])


def _cid(request: Request) -> uuid.UUID:
    try:
        return uuid.UUID(request.state.correlation_id)
    except (AttributeError, ValueError):
        return uuid.uuid4()


@router.get("/aliados", response_model=list[AliadoOut])
def buscar(categoria: str | None = Query(None), q: str | None = Query(None, max_length=60), _: Identidad = Depends(cualquier_rol),
           svc: MarketplaceService = Depends(marketplace_service), anu: AnunciosService = Depends(anuncios_service)):
    con_anuncio = {x.aliado_id for x in anu.activos_vigentes()}
    return [aliado_out(a, a.id in con_anuncio) for a in svc.buscar(categoria, q)]


@router.get("/aliados/{aliado_id}", response_model=AliadoOut)
def detalle(aliado_id: uuid.UUID, _: Identidad = Depends(cualquier_rol), svc: MarketplaceService = Depends(marketplace_service)):
    return aliado_out(svc.aliado(aliado_id))


@router.post("/solicitudes", status_code=status.HTTP_201_CREATED, response_model=SolicitudOut)
def solicitar(body: SolicitudIn, request: Request, ident: Identidad = Depends(emprendedor),
              svc: MarketplaceService = Depends(marketplace_service)):
    p = Decimal(str(body.presupuesto)) if body.presupuesto is not None else None
    return solicitud_out(svc.solicitar(ident, body.aliado_id, body.detalle, body.fecha_deseada, p, _cid(request)))


@router.get("/solicitudes", response_model=list[SolicitudOut])
def mis_solicitudes(ident: Identidad = Depends(emprendedor_o_aliado), svc: MarketplaceService = Depends(marketplace_service)):
    return [solicitud_out(s) for s in svc.mis_solicitudes(ident)]


@router.get("/solicitudes/{solicitud_id}", response_model=SolicitudOut)
def una_solicitud(solicitud_id: uuid.UUID, ident: Identidad = Depends(emprendedor_o_aliado),
                  svc: MarketplaceService = Depends(marketplace_service)):
    return solicitud_out(svc.solicitud(ident, solicitud_id))


@router.post("/solicitudes/{solicitud_id}/respuesta", response_model=SolicitudOut)
def responder(solicitud_id: uuid.UUID, body: RespuestaIn, ident: Identidad = Depends(aliado),
              svc: MarketplaceService = Depends(marketplace_service)):
    svc.responder(ident, solicitud_id, Decimal(str(body.precio)), body.fecha_propuesta, body.mensaje)
    return solicitud_out(svc.solicitud(ident, solicitud_id))


@router.post("/solicitudes/{solicitud_id}/aceptar", response_model=SolicitudOut)
def aceptar(solicitud_id: uuid.UUID, ident: Identidad = Depends(emprendedor), svc: MarketplaceService = Depends(marketplace_service)):
    svc.aceptar(ident, solicitud_id)
    return solicitud_out(svc.solicitud(ident, solicitud_id))


@router.post("/solicitudes/{solicitud_id}/cerrar", response_model=CierreOut)
def cerrar(solicitud_id: uuid.UUID, body: CierreIn, request: Request, ident: Identidad = Depends(aliado),
           svc: MarketplaceService = Depends(marketplace_service)):
    c = svc.cerrar(ident, solicitud_id, Decimal(str(body.monto)), _cid(request))
    return CierreOut(trabajo_id=c.trabajo_id, monto=float(c.monto), comision_pct=float(c.comision_pct), comision_monto=float(c.comision_monto))


@router.get("/aliado/panel", response_model=PanelOut)
def panel(ident: Identidad = Depends(aliado), svc: MarketplaceService = Depends(marketplace_service)):
    p = svc.panel(ident)
    a = svc.mi_aliado(ident)
    return PanelOut(aliado=a.nombre_comercial, solicitudes_nuevas=p.solicitudes_nuevas, trabajos_cerrados=p.trabajos_cerrados,
                    ingresos_mes=float(p.ingresos_mes), comision_mes=float(p.comision_mes),
                    anuncio_activo=anuncio_out(p.anuncio_activo) if p.anuncio_activo else None, avisos=p.avisos)
