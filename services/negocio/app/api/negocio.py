import uuid

from fastapi import APIRouter, Depends, Request, Response, status

from app.core.dependencias import emprendedor, negocio_service
from app.schemas.negocio import (CompletarOut, FinanzasIn, FinanzasOut, NegocioOut, PerfilNegocioIn, ProductoIn,
                                 ProductoOut, ZonaIn, ZonaOut)
from app.services.entidades import EstadoOnboarding, Producto
from app.services.negocio_service import NegocioService
from rumbo_common.seguridad import Identidad

router = APIRouter(prefix="/negocio", tags=["negocio"])


def _cid(request: Request) -> uuid.UUID:
    try:
        return uuid.UUID(request.state.correlation_id)
    except (AttributeError, ValueError):
        return uuid.uuid4()


def _neg(e: EstadoOnboarding) -> NegocioOut:
    n, f, z = e.negocio, e.finanzas, e.zona
    return NegocioOut(
        id=n.id, nombre=n.nombre, rubro=n.rubro, distrito=n.distrito, antiguedad=n.antiguedad, canales=n.canales,
        onboarding_paso=n.onboarding_paso, onboarding_completado=n.onboarding_completado_at is not None, productos=e.productos,
        finanzas=FinanzasOut(capital=float(f.capital), presupuesto_mensual=float(f.presupuesto_mensual), objetivo=f.objetivo) if f else None,
        zona=ZonaOut(lat=z.lat and float(z.lat), lng=z.lng and float(z.lng), radio_km=float(z.radio_km),
                     distrito_respaldo=z.distrito_respaldo) if z else None,
    )


def _prod(p: Producto) -> ProductoOut:
    return ProductoOut(id=p.id, nombre=p.nombre, costo=float(p.costo), precio=float(p.precio),
                       margen_pct=float(p.margen_pct), a_perdida=p.a_perdida, foto_url=p.foto_url)


@router.get("", response_model=NegocioOut)
def obtener(ident: Identidad = Depends(emprendedor), svc: NegocioService = Depends(negocio_service)):
    return _neg(svc.estado(ident))


@router.put("", response_model=NegocioOut)
def guardar_perfil(body: PerfilNegocioIn, request: Request, ident: Identidad = Depends(emprendedor),
                   svc: NegocioService = Depends(negocio_service)):
    svc.guardar_perfil(ident, body.nombre, body.distrito, body.antiguedad, body.canales, _cid(request))
    return _neg(svc.estado(ident))


@router.get("/productos", response_model=list[ProductoOut])
def listar(ident: Identidad = Depends(emprendedor), svc: NegocioService = Depends(negocio_service)):
    return [_prod(p) for p in svc.productos(ident)]


@router.post("/productos", status_code=status.HTTP_201_CREATED, response_model=ProductoOut)
def agregar(body: ProductoIn, request: Request, ident: Identidad = Depends(emprendedor),
            svc: NegocioService = Depends(negocio_service)):
    return _prod(svc.agregar_producto(ident, body.nombre, body.costo, body.precio, body.foto_url, _cid(request)))


@router.put("/productos/{producto_id}", response_model=ProductoOut)
def editar(producto_id: uuid.UUID, body: ProductoIn, ident: Identidad = Depends(emprendedor),
           svc: NegocioService = Depends(negocio_service)):
    return _prod(svc.editar_producto(ident, producto_id, body.nombre, body.costo, body.precio, body.foto_url))


@router.delete("/productos/{producto_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar(producto_id: uuid.UUID, ident: Identidad = Depends(emprendedor),
             svc: NegocioService = Depends(negocio_service)):
    svc.eliminar_producto(ident, producto_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/finanzas", response_model=FinanzasOut)
def finanzas(body: FinanzasIn, request: Request, ident: Identidad = Depends(emprendedor),
             svc: NegocioService = Depends(negocio_service)):
    f = svc.guardar_finanzas(ident, body.capital, body.presupuesto_mensual, body.objetivo, _cid(request))
    return FinanzasOut(capital=float(f.capital), presupuesto_mensual=float(f.presupuesto_mensual), objetivo=f.objetivo)


@router.put("/zona", response_model=ZonaOut)
def zona(body: ZonaIn, request: Request, ident: Identidad = Depends(emprendedor),
         svc: NegocioService = Depends(negocio_service)):
    z = svc.guardar_zona(ident, body.lat, body.lng, body.radio_km, body.distrito_respaldo, _cid(request))
    return ZonaOut(lat=z.lat and float(z.lat), lng=z.lng and float(z.lng), radio_km=float(z.radio_km),
                   distrito_respaldo=z.distrito_respaldo)


@router.post("/onboarding/completar", status_code=status.HTTP_202_ACCEPTED, response_model=CompletarOut)
def completar(request: Request, ident: Identidad = Depends(emprendedor), svc: NegocioService = Depends(negocio_service)):
    return CompletarOut(analisis_id=svc.completar(ident, _cid(request)))


@router.post("/reanalizar", status_code=status.HTTP_202_ACCEPTED, response_model=CompletarOut)
def reanalizar(request: Request, ident: Identidad = Depends(emprendedor), svc: NegocioService = Depends(negocio_service)):
    """HU-027 esc. 1: análisis y plan nuevos con los datos editados en Configuración › Mi negocio."""
    return CompletarOut(analisis_id=svc.reanalizar(ident, _cid(request)))
