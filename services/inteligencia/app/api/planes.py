"""HU-013 a HU-016: plan estratégico, «¿Te parece este plan?», inversión y promociones."""
import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, Request, status

from app.api.analisis import _cid
from app.core.dependencias import emprendedor, generar_inicial_en_segundo_plano, generar_version_en_segundo_plano, plan_service
from app.schemas.plan import (AccionIn, AccionOut, AjustePlanIn, DistribucionOut, EstrategiaOut, InversionOut, NuevoPlanIn,
                              PlanOut, PromocionOut)
from app.services import reglas_plan as RP
from app.services.entidades import Plan
from app.services.plan_service import PlanService
from rumbo_common.seguridad import Identidad

router = APIRouter(tags=["inteligencia"])


def _plan(svc: PlanService, p: Plan) -> PlanOut:
    v = svc.version_actual(p)
    _, presupuesto = svc.capital(p)
    return PlanOut(
        id=p.id, analisis_id=p.analisis_id, estado=p.estado, version=p.version_actual,
        objetivo=v.objetivo if v else "", pedidos_meta=v.pedidos_meta if v else None,
        estrategias=[EstrategiaOut(p=e.p, descripcion=e.descripcion) for e in v.estrategias] if v else [],
        acciones=[AccionOut(id=a.id, descripcion=a.descripcion, semana=a.semana, costo_estimado=float(a.costo_estimado),
                            canal=a.canal, p=a.p, promocion_id=a.promocion_id, completada=a.completada)
                  for a in v.acciones] if v else [],
        origen=v.origen if v else None, motivo_ajuste=v.motivo_ajuste if v else None,
        generado_at=v.created_at if v else None, aprobado_at=p.aprobado_at,
        regeneraciones_restantes_hoy=svc.restantes_hoy(p), puede_exportar=p.estado == "aprobado",
        generando=p.generando_desde is not None, demorado=svc.demorado(p), error_codigo=p.error_codigo,
        presupuesto_mensual=presupuesto,
        inversion_total=float(v.inversion.monto_total) if v and v.inversion else 0.0,
    )


@router.get("/planes/actual", response_model=PlanOut)
def actual(ident: Identidad = Depends(emprendedor), svc: PlanService = Depends(plan_service)):
    return _plan(svc, svc.actual(ident))


@router.post("/planes", status_code=status.HTTP_202_ACCEPTED, response_model=PlanOut)
def generar(body: NuevoPlanIn, request: Request, tareas: BackgroundTasks, ident: Identidad = Depends(emprendedor),
            svc: PlanService = Depends(plan_service)):
    """Para análisis que no tienen plan (por ejemplo, los hechos antes de la Iteración 3C)."""
    plan, hay_que_generar = svc.solicitar_inicial(ident, body.analisis_id)
    if hay_que_generar:
        tareas.add_task(generar_inicial_en_segundo_plano, plan.analisis_id, _cid(request))
    return _plan(svc, plan)


@router.post("/planes/{plan_id}/aprobar", response_model=PlanOut)
def aprobar(plan_id: uuid.UUID, request: Request, ident: Identidad = Depends(emprendedor),
            svc: PlanService = Depends(plan_service)):
    return _plan(svc, svc.aprobar(ident, plan_id, _cid(request)))


@router.post("/planes/{plan_id}/ajustar", status_code=status.HTTP_202_ACCEPTED, response_model=PlanOut)
def ajustar(plan_id: uuid.UUID, body: AjustePlanIn, request: Request, tareas: BackgroundTasks,
            ident: Identidad = Depends(emprendedor), svc: PlanService = Depends(plan_service)):
    plan = svc.solicitar_ajuste(ident, plan_id, body.ajustes_rapidos, body.comentario)
    tareas.add_task(generar_version_en_segundo_plano, plan.id, "ajustado", body.ajustes_rapidos, body.comentario, _cid(request))
    return _plan(svc, plan)


@router.post("/planes/{plan_id}/regenerar", status_code=status.HTTP_202_ACCEPTED, response_model=PlanOut)
def regenerar(plan_id: uuid.UUID, request: Request, tareas: BackgroundTasks, ident: Identidad = Depends(emprendedor),
              svc: PlanService = Depends(plan_service)):
    plan = svc.solicitar_regeneracion(ident, plan_id)
    origen = "regenerado" if plan.version_actual else "generado"   # sin versión: es el reintento de la primera
    tareas.add_task(generar_version_en_segundo_plano, plan.id, origen, [], None, _cid(request))
    return _plan(svc, plan)


@router.get("/planes/{plan_id}/inversion", response_model=InversionOut)
def inversion(plan_id: uuid.UUID, ident: Identidad = Depends(emprendedor), svc: PlanService = Depends(plan_service)):
    v, semanas, tope, capital = svc.inversion(ident, plan_id)
    i = v.inversion
    return InversionOut(monto_total=float(i.monto_total), pct_capital=float(i.pct_capital), tope=float(tope), capital=capital,
                        distribucion=[DistribucionOut(canal=c, monto=float(m)) for c, m in i.distribucion],
                        retorno_min=float(i.retorno_min), retorno_max=float(i.retorno_max),
                        retorno_por_semana=[float(x) for x in semanas], aviso=RP.AVISO_RETORNO)


@router.post("/planes/{plan_id}/acciones", status_code=status.HTTP_201_CREATED, response_model=PlanOut)
def agregar_accion(plan_id: uuid.UUID, body: AccionIn, ident: Identidad = Depends(emprendedor),
                   svc: PlanService = Depends(plan_service)):
    return _plan(svc, svc.agregar_promocion(ident, plan_id, body.promocion_id, body.semana))


@router.get("/analisis/{analisis_id}/promociones", response_model=list[PromocionOut])
def promociones(analisis_id: uuid.UUID, ident: Identidad = Depends(emprendedor), svc: PlanService = Depends(plan_service)):
    ps, agregadas = svc.promociones(ident, analisis_id)
    return [PromocionOut(id=p.id, titulo=p.titulo, justificacion=p.justificacion, tipo=p.tipo,
                         costo_estimado=float(p.costo_estimado), basada_en_resenas=p.basada_en_resenas, en_plan=p.id in agregadas)
            for p in ps]
