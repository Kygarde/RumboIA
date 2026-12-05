"""HU-022, HU-023 y HU-024 (anuncios): crear, listar, patrocinados, interacciones y moderación del admin."""
import uuid
from decimal import Decimal

from fastapi import APIRouter, Depends, Query, Request, Response, status

from app.api.mapeo import aliado_out, anuncio_out
from app.api.marketplace import _cid
from app.core.dependencias import admin, aliado, anuncios_service, cualquier_rol
from app.schemas.marketplace import AnuncioIn, AnuncioOut, AnuncioPatrocinadoOut, InteraccionIn, RechazoIn
from app.services.anuncios_service import AnunciosService
from rumbo_common.seguridad import Identidad

router = APIRouter(tags=["marketplace"])


@router.post("/anuncios", status_code=status.HTTP_201_CREATED, response_model=AnuncioOut)
def crear(body: AnuncioIn, request: Request, ident: Identidad = Depends(aliado), svc: AnunciosService = Depends(anuncios_service)):
    x = svc.crear(ident, body.titulo, body.categoria, body.distrito, body.semanas, Decimal(str(body.presupuesto)), body.enviar, _cid(request))
    return anuncio_out(x)


@router.get("/anuncios/mios", response_model=list[AnuncioOut])
def mios(ident: Identidad = Depends(aliado), svc: AnunciosService = Depends(anuncios_service)):
    return [anuncio_out(x) for x in svc.mios(ident)]


@router.get("/anuncios/patrocinados", response_model=list[AnuncioPatrocinadoOut])
def patrocinados(ident: Identidad = Depends(cualquier_rol), svc: AnunciosService = Depends(anuncios_service)):
    out = []
    for x in svc.patrocinados(ident):
        a = svc.aliado(x.aliado_id)
        out.append(AnuncioPatrocinadoOut(anuncio_id=x.id, titulo=x.titulo, aliado=aliado_out(a, True)))
    return out


@router.post("/anuncios/{anuncio_id}/enviar", response_model=AnuncioOut)
def enviar(anuncio_id: uuid.UUID, request: Request, ident: Identidad = Depends(aliado), svc: AnunciosService = Depends(anuncios_service)):
    return anuncio_out(svc.enviar_borrador(ident, anuncio_id, _cid(request)))


@router.post("/anuncios/{anuncio_id}/interacciones", status_code=status.HTTP_204_NO_CONTENT)
def interaccion(anuncio_id: uuid.UUID, body: InteraccionIn, request: Request, ident: Identidad = Depends(cualquier_rol),
                svc: AnunciosService = Depends(anuncios_service)):
    svc.interaccion(ident, anuncio_id, body.tipo, _cid(request))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/admin/anuncios", response_model=list[AnuncioOut], tags=["admin"])
def por_estado(estado: str = Query("en_revision"), _: Identidad = Depends(admin), svc: AnunciosService = Depends(anuncios_service)):
    return [anuncio_out(x) for x in svc.por_estado(estado)]


@router.post("/admin/anuncios/{anuncio_id}/aprobar", response_model=AnuncioOut, tags=["admin"])
def aprobar(anuncio_id: uuid.UUID, request: Request, ident: Identidad = Depends(admin), svc: AnunciosService = Depends(anuncios_service)):
    return anuncio_out(svc.aprobar(ident, anuncio_id, _cid(request)))


@router.post("/admin/anuncios/{anuncio_id}/rechazar", response_model=AnuncioOut, tags=["admin"])
def rechazar(anuncio_id: uuid.UUID, body: RechazoIn, request: Request, ident: Identidad = Depends(admin),
             svc: AnunciosService = Depends(anuncios_service)):
    return anuncio_out(svc.rechazar(ident, anuncio_id, body.motivo, _cid(request)))
