import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, Request, status

from app.core.dependencias import analisis_service, ejecutar_en_segundo_plano, emprendedor
from app.schemas.analisis import (AmpliarIn, CompetidorOut, DiagnosticoPOut, EstadoAnalisisOut, HallazgoOut, PosicionamientoOut,
                                  PuntoOut)
from app.services.analisis_service import AnalisisService
from app.services import reglas as R
from app.services.entidades import Analisis
from rumbo_common.seguridad import Identidad

router = APIRouter(prefix="/analisis", tags=["inteligencia"])


def _cid(request: Request) -> uuid.UUID:
    try:
        return uuid.UUID(request.state.correlation_id)
    except (AttributeError, ValueError):
        return uuid.uuid4()


def _estado(a: Analisis) -> EstadoAnalisisOut:
    lat, lng = R.punto_de(a.snapshot.get("zona", {}), a.snapshot.get("distrito"))
    return EstadoAnalisisOut(centro_lat=lat, centro_lng=lng, id=a.id, estado=a.estado, progreso_pct=AnalisisService.progreso(a),
                             etapas=AnalisisService.etapas(a), competidores_encontrados=a.competidores,
                             error_codigo=a.error_codigo, radio_km=float(a.radio_km), fuente=a.fuente)


@router.get("/actual", response_model=EstadoAnalisisOut)
def actual(ident: Identidad = Depends(emprendedor), svc: AnalisisService = Depends(analisis_service)):
    return _estado(svc.actual(ident))


@router.get("/{analisis_id}", response_model=EstadoAnalisisOut)
def estado(analisis_id: uuid.UUID, ident: Identidad = Depends(emprendedor), svc: AnalisisService = Depends(analisis_service)):
    return _estado(svc.estado(ident, analisis_id))


@router.post("/{analisis_id}/reintentar", status_code=status.HTTP_202_ACCEPTED, response_model=EstadoAnalisisOut)
def reintentar(analisis_id: uuid.UUID, request: Request, tareas: BackgroundTasks, ident: Identidad = Depends(emprendedor),
               svc: AnalisisService = Depends(analisis_service)):
    a = svc.reintentar(ident, analisis_id)
    tareas.add_task(ejecutar_en_segundo_plano, a.id, _cid(request))
    return _estado(a)


@router.post("/{analisis_id}/ampliar", status_code=status.HTTP_202_ACCEPTED, response_model=EstadoAnalisisOut)
def ampliar(analisis_id: uuid.UUID, body: AmpliarIn, request: Request, tareas: BackgroundTasks,
            ident: Identidad = Depends(emprendedor), svc: AnalisisService = Depends(analisis_service)):
    a = svc.ampliar(ident, analisis_id, body.radio_km)
    tareas.add_task(ejecutar_en_segundo_plano, a.id, _cid(request))
    return _estado(a)


@router.get("/{analisis_id}/competidores", response_model=list[CompetidorOut])
def competidores(analisis_id: uuid.UUID, amenaza: str | None = None, ident: Identidad = Depends(emprendedor),
                 svc: AnalisisService = Depends(analisis_service)):
    return [CompetidorOut(id=c.id, nombre=c.nombre, lat=c.lat, lng=c.lng, distancia_km=c.distancia_km,
                          precio_promedio=None if c.precio_promedio is None else float(c.precio_promedio),
                          calificacion=c.calificacion, num_resenas=c.num_resenas, amenaza=c.amenaza,
                          fuente_url=c.fuente_ref if (c.fuente_ref or "").startswith("https://") else None)
            for c in svc.competidores(ident, analisis_id, amenaza)]


@router.get("/{analisis_id}/posicionamiento", response_model=PosicionamientoOut)
def posicionamiento(analisis_id: uuid.UUID, ident: Identidad = Depends(emprendedor),
                    svc: AnalisisService = Depends(analisis_service)):
    p = svc.posicionamiento(ident, analisis_id)
    return PosicionamientoOut(x_precio=p.x_precio, y_calidad=p.y_calidad, cuadrante=p.cuadrante, lectura=p.lectura,
                              es_referencial=p.es_referencial, competidores=[PuntoOut(x=x, y=y) for x, y in p.competidores])


@router.get("/{analisis_id}/diagnostico-4p", response_model=list[DiagnosticoPOut])
def diagnostico(analisis_id: uuid.UUID, ident: Identidad = Depends(emprendedor),
                svc: AnalisisService = Depends(analisis_service)):
    return [DiagnosticoPOut(p=d.p, puntaje=d.puntaje, hallazgos=[HallazgoOut(texto=h.texto, evidencia=h.evidencia) for h in d.hallazgos])
            for d in svc.diagnostico(ident, analisis_id)]
