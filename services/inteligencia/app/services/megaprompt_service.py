"""Casos de uso del megaprompt: HU-017 (exportar) y HU-018 (historial). Sin FastAPI ni SQLAlchemy.

Solo un plan APROBADO se exporta. La vista previa no guarda nada; «Generar megaprompt» guarda la exportación con su
versión del plan y publica MegapromptExportado (A-05)."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Callable

from rumbo_common.bus import Publicador
from rumbo_common.errores import conflicto, validacion
from rumbo_common.eventos import Evento
from rumbo_common.seguridad import Identidad

from . import reglas_megaprompt as RM
from . import reglas_plan as RP
from .entidades import Exportacion
from .plan_service import PlanService
from .puertos import AnalisisRepo, PlanRepo, UnidadTrabajo

AVISO_NO_APROBADO = "Aprueba tu plan para exportarlo"


def _ahora() -> datetime:
    return datetime.now(timezone.utc)


class MegapromptService:
    def __init__(self, analisis: AnalisisRepo, planes: PlanRepo, uow: UnidadTrabajo, publicador: Publicador,
                 planes_svc: PlanService, reloj: Callable[[], datetime] = _ahora) -> None:
        self._a, self._p, self._uow, self._pub, self._ps, self._reloj = analisis, planes, uow, publicador, planes_svc, reloj

    @staticmethod
    def _validar(ia: str | None, secciones: list[str] | None, tarea: str | None) -> tuple[str, list[str], str]:
        e = []
        if ia not in RM.IAS:
            e.append({"campo": "ia_destino", "mensaje": "Elige la IA de destino"})
        secciones = list(dict.fromkeys(secciones or []))
        if not secciones:
            e.append({"campo": "secciones", "mensaje": "Marca al menos una sección"})
        elif any(x not in RM.SECCIONES for x in secciones):
            e.append({"campo": "secciones", "mensaje": "Sección no reconocida"})
        tarea = (tarea or "").strip()
        if not 3 <= len(tarea) <= 120:
            e.append({"campo": "tarea", "mensaje": "Elige qué le pedirás a la IA"})
        if e:
            raise validacion(e)
        return ia, [x for x in RM.SECCIONES if x in secciones], tarea

    def _armar(self, ident: Identidad, plan_id: uuid.UUID, ia, secciones, tarea):
        ia, secciones, tarea = self._validar(ia, secciones, tarea)
        plan = self._ps._mio(ident, plan_id)                   # anti-IDOR: 404 si no es tuyo
        if plan.estado != "aprobado" or plan.generando_desde is not None:
            raise conflicto("PLN-NO-APROBADO", AVISO_NO_APROBADO)   # HU-017 esc. 3
        v = self._ps.version_actual(plan)
        a = self._a.por_id(plan.analisis_id)
        capital, presupuesto = self._ps.capital(plan)
        datos = RM.DatosMegaprompt(snapshot=a.snapshot, radio_km=float(a.radio_km), posicionamiento=self._a.posicionamiento(a.id),
                                   competidores=self._a.competidores(a.id), diagnostico=self._a.diagnostico(a.id), version=v,
                                   capital=capital, presupuesto=presupuesto, tope=RP.tope_inversion(capital, presupuesto))
        contenido = RM.construir(datos, ia, secciones, tarea)
        return plan, v, ia, secciones, tarea, contenido

    def vista_previa(self, ident: Identidad, plan_id: uuid.UUID, ia, secciones, tarea) -> Exportacion:
        plan, v, ia, secciones, tarea, contenido = self._armar(ident, plan_id, ia, secciones, tarea)
        return Exportacion(plan_id=plan.id, version_id=v.id, usuario_id=plan.usuario_id, ia_destino=ia,
                           tarea=RM.tarea_de(tarea)[0], contenido_md=contenido, palabras=RM.palabras(contenido),
                           secciones=secciones, created_at=self._reloj())

    def exportar(self, ident: Identidad, plan_id: uuid.UUID, ia, secciones, tarea, cid: uuid.UUID) -> Exportacion:
        e = self.vista_previa(ident, plan_id, ia, secciones, tarea)
        self._p.guardar_exportacion(e)
        self._uow.commit()
        self._pub.publicar(Evento(type="MegapromptExportado", producer="inteligencia", correlation_id=cid, user_id=e.usuario_id,
                                  data={"plan_id": str(e.plan_id), "ia_destino": e.ia_destino, "palabras": e.palabras}))
        return e

    def historial(self, ident: Identidad) -> list[Exportacion]:
        """HU-018: las exportaciones del usuario, de la más reciente a la más antigua."""
        return self._p.exportaciones(ident.usuario_id)
