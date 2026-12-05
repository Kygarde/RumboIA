"""HU-019: registrar ventas y compararlas con la meta del plan aprobado."""
from fastapi import APIRouter, Depends, Request, status

from app.api.negocio import _cid
from app.core.dependencias import emprendedor, seguimiento_service
from app.schemas.seguimiento import PuntoSerie, SeguimientoOut, VentaIn, VentaOut
from app.services.seguimiento_service import Seguimiento, SeguimientoService
from rumbo_common.seguridad import Identidad

router = APIRouter(prefix="/negocio", tags=["negocio"])


def _out(s: Seguimiento) -> SeguimientoOut:
    m = s.meta
    return SeguimientoOut(plan_id=m.plan_id, pedidos=s.pedidos, pedidos_meta=m.pedidos_meta, ventas_total=float(s.ventas_total),
                          avance_pct=s.avance_pct, semana_actual=s.semana_actual, terminado=s.terminado, inicio=m.inicio, fin=m.fin,
                          inversion_usada=float(s.inversion_a_la_fecha), inversion_total=float(m.inversion_total),
                          serie=[PuntoSerie(**x) for x in s.serie], sugerencia=s.sugerencia,
                          estrategia_principal=m.estrategia_principal,
                          recientes=[VentaOut(id=v.id, monto=float(v.monto), fecha=v.fecha, producto=v.producto_nombre) for v in s.recientes])


@router.get("/seguimiento", response_model=SeguimientoOut)
def seguimiento(ident: Identidad = Depends(emprendedor), svc: SeguimientoService = Depends(seguimiento_service)):
    return _out(svc.seguimiento(ident))


@router.post("/ventas", status_code=status.HTTP_201_CREATED, response_model=SeguimientoOut)
def registrar_venta(body: VentaIn, request: Request, ident: Identidad = Depends(emprendedor),
                    svc: SeguimientoService = Depends(seguimiento_service)):
    return _out(svc.registrar_venta(ident, body.monto, body.producto_id, body.fecha, _cid(request)))
