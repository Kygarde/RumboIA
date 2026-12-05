"""Implementación de los puertos con SQLAlchemy 2 (consultas parametrizadas: sin inyección SQL)."""
from __future__ import annotations

import uuid
from decimal import Decimal

from datetime import datetime

from sqlalchemy import delete, func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models.orm import (AccionORM, AnalisisORM, CompetidorORM, DiagnosticoORM, DistribucionORM, EstrategiaORM,
                            EventoProcesadoORM, ExportacionORM, ExportacionSeccionORM, HallazgoORM, InversionORM, LlamadaIAORM, PlanORM, PosicionamientoORM,
                            PromocionORM, VersionPlanORM)
from app.services.entidades import (P_ORDEN, Accion, Analisis, Competidor, DiagnosticoP, Estrategia, Exportacion, Hallazgo,
                                    Inversion,
                                    LlamadaIA, Plan, Posicionamiento, Promocion, VersionPlan)

_CAMPOS = ("estado", "etapa", "intentos", "fuente", "radio_km", "error_codigo", "iniciado_at", "completado_at")


def _f(v: Decimal | None) -> float | None:
    return None if v is None else float(v)


class AnalisisSQL:
    def __init__(self, s: Session) -> None:
        self.s = s

    def registrar_evento(self, event_id: uuid.UUID) -> bool:
        r = self.s.execute(insert(EventoProcesadoORM).values(event_id=event_id).on_conflict_do_nothing()
                           .returning(EventoProcesadoORM.event_id))
        return r.first() is not None

    def borrar_de_usuario(self, usuario_id: uuid.UUID) -> int:
        """Orden por las llaves foráneas: megaprompts → planes (con sus versiones en cascada) → análisis (con resultados en cascada)."""
        self.s.execute(delete(ExportacionORM).where(ExportacionORM.usuario_id == usuario_id))
        self.s.execute(delete(PlanORM).where(PlanORM.usuario_id == usuario_id))
        r = self.s.execute(delete(AnalisisORM).where(AnalisisORM.usuario_id == usuario_id))
        return r.rowcount or 0

    def _a(self, o: AnalisisORM) -> Analisis:
        a = Analisis(id=o.id, usuario_id=o.usuario_id, negocio_id=o.negocio_id, snapshot=o.snapshot_negocio,
                     created_at=o.created_at, **{c: getattr(o, c) for c in _CAMPOS})
        a.competidores = self.s.scalar(select(func.count()).select_from(CompetidorORM)
                                       .where(CompetidorORM.analisis_id == o.id)) or 0
        return a

    def agregar(self, a: Analisis) -> None:
        self.s.add(AnalisisORM(id=a.id, negocio_id=a.negocio_id, usuario_id=a.usuario_id, snapshot_negocio=a.snapshot,
                               **{c: getattr(a, c) for c in _CAMPOS}))
        self.s.flush()

    def por_id(self, analisis_id: uuid.UUID) -> Analisis | None:
        o = self.s.get(AnalisisORM, analisis_id)
        return self._a(o) if o else None

    def ultimo_de_usuario(self, usuario_id: uuid.UUID) -> Analisis | None:
        o = self.s.scalar(select(AnalisisORM).where(AnalisisORM.usuario_id == usuario_id)
                          .order_by(AnalisisORM.created_at.desc()).limit(1))
        return self._a(o) if o else None

    def guardar(self, a: Analisis) -> None:
        o = self.s.get(AnalisisORM, a.id)
        for c in _CAMPOS:
            setattr(o, c, getattr(a, c))
        self.s.flush()

    def limpiar_resultados(self, analisis_id: uuid.UUID) -> None:
        self.s.execute(delete(CompetidorORM).where(CompetidorORM.analisis_id == analisis_id))
        self.s.execute(delete(PosicionamientoORM).where(PosicionamientoORM.analisis_id == analisis_id))
        self.s.execute(delete(DiagnosticoORM).where(DiagnosticoORM.analisis_id == analisis_id))  # hallazgos en cascada

    def guardar_competidores(self, analisis_id: uuid.UUID, cs: list[Competidor]) -> None:
        self.s.execute(delete(CompetidorORM).where(CompetidorORM.analisis_id == analisis_id))
        self.s.add_all([CompetidorORM(id=c.id, analisis_id=analisis_id, nombre=c.nombre[:160], lat=c.lat, lng=c.lng,
                                      distancia_km=c.distancia_km, precio_promedio=c.precio_promedio,
                                      calificacion=c.calificacion, num_resenas=c.num_resenas, amenaza=c.amenaza,
                                      fuente_ref=c.fuente_ref) for c in cs])
        self.s.flush()

    def competidores(self, analisis_id: uuid.UUID, amenaza: str | None = None) -> list[Competidor]:
        q = select(CompetidorORM).where(CompetidorORM.analisis_id == analisis_id)
        if amenaza:
            q = q.where(CompetidorORM.amenaza == amenaza)
        orden = {"alta": 0, "media": 1, "baja": 2}
        out = [Competidor(nombre=o.nombre, lat=_f(o.lat), lng=_f(o.lng), distancia_km=float(o.distancia_km),
                          precio_promedio=o.precio_promedio, calificacion=_f(o.calificacion), num_resenas=o.num_resenas,
                          amenaza=o.amenaza, fuente_ref=o.fuente_ref, id=o.id) for o in self.s.scalars(q)]
        return sorted(out, key=lambda c: (orden[c.amenaza], c.distancia_km))

    def guardar_posicionamiento(self, analisis_id: uuid.UUID, p: Posicionamiento) -> None:
        self.s.merge(PosicionamientoORM(analisis_id=analisis_id, x_precio=p.x_precio, y_calidad=p.y_calidad,
                                        cuadrante=p.cuadrante, lectura=p.lectura, es_referencial=p.es_referencial,
                                        puntos=[list(x) for x in p.competidores]))
        self.s.flush()

    def posicionamiento(self, analisis_id: uuid.UUID) -> Posicionamiento | None:
        o = self.s.get(PosicionamientoORM, analisis_id)
        if not o:
            return None
        return Posicionamiento(float(o.x_precio), float(o.y_calidad), o.cuadrante, o.lectura, o.es_referencial,
                               [tuple(x) for x in (o.puntos or [])])

    def guardar_diagnostico(self, analisis_id: uuid.UUID, d: list[DiagnosticoP]) -> None:
        self.s.execute(delete(DiagnosticoORM).where(DiagnosticoORM.analisis_id == analisis_id))
        for x in d:
            o = DiagnosticoORM(id=uuid.uuid4(), analisis_id=analisis_id, p=x.p, puntaje=x.puntaje)
            self.s.add(o)
            self.s.add_all([HallazgoORM(id=uuid.uuid4(), diagnostico_id=o.id, texto=h.texto, evidencia=h.evidencia)
                            for h in x.hallazgos])
        self.s.flush()

    def diagnostico(self, analisis_id: uuid.UUID) -> list[DiagnosticoP]:
        ds = list(self.s.scalars(select(DiagnosticoORM).where(DiagnosticoORM.analisis_id == analisis_id)))
        out = []
        for o in sorted(ds, key=lambda o: P_ORDEN.index(o.p)):
            hs = self.s.scalars(select(HallazgoORM).where(HallazgoORM.diagnostico_id == o.id))
            out.append(DiagnosticoP(o.p, o.puntaje, [Hallazgo(h.texto, h.evidencia) for h in hs]))
        return out

    def registrar_llamada(self, ll: LlamadaIA) -> None:
        self.s.add(LlamadaIAORM(analisis_id=ll.analisis_id, tipo=ll.tipo, modelo=ll.modelo[:60], tokens_in=ll.tokens_in,
                                tokens_out=ll.tokens_out, duracion_ms=ll.duracion_ms, exito=ll.exito,
                                error=(ll.error or None) and ll.error[:255]))
        self.s.flush()


_CAMPOS_PLAN = ("estado", "version_actual", "generando_desde", "error_codigo", "aprobado_at")


class PlanSQL:
    """Plan, versiones, acciones, inversión y promociones (Iteración 3C)."""

    def __init__(self, s: Session) -> None:
        self.s = s

    @staticmethod
    def _p(o: PlanORM) -> Plan:
        return Plan(id=o.id, usuario_id=o.usuario_id, negocio_id=o.negocio_id, analisis_id=o.analisis_id,
                    created_at=o.created_at, **{c: getattr(o, c) for c in _CAMPOS_PLAN})

    def agregar_plan(self, p: Plan) -> None:
        extra = {"created_at": p.created_at} if p.created_at else {}
        self.s.add(PlanORM(id=p.id, usuario_id=p.usuario_id, negocio_id=p.negocio_id, analisis_id=p.analisis_id,
                           **{c: getattr(p, c) for c in _CAMPOS_PLAN}, **extra))
        self.s.flush()

    def plan_por_id(self, plan_id: uuid.UUID) -> Plan | None:
        o = self.s.get(PlanORM, plan_id, populate_existing=True)
        return self._p(o) if o else None

    def plan_de_analisis(self, analisis_id: uuid.UUID) -> Plan | None:
        o = self.s.scalar(select(PlanORM).where(PlanORM.analisis_id == analisis_id).limit(1)
                          .execution_options(populate_existing=True))
        return self._p(o) if o else None

    def plan_actual_de_usuario(self, usuario_id: uuid.UUID) -> Plan | None:
        o = self.s.scalar(select(PlanORM).where(PlanORM.usuario_id == usuario_id, PlanORM.estado != "archivado")
                          .order_by(PlanORM.created_at.desc()).limit(1).execution_options(populate_existing=True))
        return self._p(o) if o else None

    def guardar_plan(self, p: Plan) -> None:
        o = self.s.get(PlanORM, p.id)
        for c in _CAMPOS_PLAN:
            setattr(o, c, getattr(p, c))
        self.s.flush()

    def archivar_otros(self, usuario_id: uuid.UUID, excepto: uuid.UUID) -> None:
        self.s.execute(update(PlanORM)
                       .where(PlanORM.usuario_id == usuario_id, PlanORM.id != excepto, PlanORM.estado != "archivado")
                       .values(estado="archivado", aprobado_at=None, generando_desde=None, updated_at=func.now())
                       .execution_options(synchronize_session=False))
        self.s.flush()

    def agregar_version(self, v: VersionPlan) -> None:
        extra = {"created_at": v.created_at} if v.created_at else {}
        self.s.add(VersionPlanORM(id=v.id, plan_id=v.plan_id, numero=v.numero, origen=v.origen, objetivo=v.objetivo,
                                  pedidos_meta=v.pedidos_meta, motivo_ajuste=v.motivo_ajuste, **extra))
        self.s.flush()
        self.s.add_all([EstrategiaORM(id=e.id, version_id=v.id, p=e.p, descripcion=e.descripcion) for e in v.estrategias])
        self.s.flush()
        for a in v.acciones:
            self.agregar_accion(v.id, a)
        if v.inversion is not None:
            self.guardar_inversion(v.id, v.inversion)

    def version(self, plan_id: uuid.UUID, numero: int) -> VersionPlan | None:
        o = self.s.scalar(select(VersionPlanORM).where(VersionPlanORM.plan_id == plan_id, VersionPlanORM.numero == numero))
        if o is None:
            return None
        v = VersionPlan(plan_id=o.plan_id, numero=o.numero, origen=o.origen, objetivo=o.objetivo, pedidos_meta=o.pedidos_meta,
                        motivo_ajuste=o.motivo_ajuste, id=o.id, created_at=o.created_at)
        orden_p = {p: i for i, p in enumerate(P_ORDEN)}
        ests = sorted(self.s.scalars(select(EstrategiaORM).where(EstrategiaORM.version_id == o.id)), key=lambda e: orden_p[e.p])
        v.estrategias = [Estrategia(p=e.p, descripcion=e.descripcion, id=e.id) for e in ests]
        p_de = {e.id: e.p for e in ests}
        acc = self.s.scalars(select(AccionORM).where(AccionORM.version_id == o.id))
        v.acciones = sorted((Accion(descripcion=a.descripcion, semana=a.semana, costo_estimado=a.costo_estimado, canal=a.canal,
                                    p=p_de.get(a.estrategia_id, "promocion"), estrategia_id=a.estrategia_id,
                                    promocion_id=a.promocion_id, completada=a.completada, id=a.id) for a in acc),
                            key=lambda a: (a.semana, orden_p[a.p], a.descripcion))
        inv = self.s.get(InversionORM, o.id, populate_existing=True)
        if inv is not None:
            dist = self.s.scalars(select(DistribucionORM).where(DistribucionORM.version_id == o.id))
            v.inversion = Inversion(inv.monto_total, inv.pct_capital, inv.retorno_min, inv.retorno_max,
                                    sorted(((d.canal, d.monto) for d in dist), key=lambda x: (-x[1], x[0])))
        return v

    def contar_versiones(self, plan_id: uuid.UUID, desde: datetime, origenes: tuple[str, ...]) -> int:
        return self.s.scalar(select(func.count()).select_from(VersionPlanORM)
                             .where(VersionPlanORM.plan_id == plan_id, VersionPlanORM.origen.in_(origenes),
                                    VersionPlanORM.created_at >= desde)) or 0

    def agregar_accion(self, version_id: uuid.UUID, a: Accion) -> None:
        self.s.add(AccionORM(id=a.id, version_id=version_id, estrategia_id=a.estrategia_id, promocion_id=a.promocion_id,
                             descripcion=a.descripcion, semana=a.semana, costo_estimado=a.costo_estimado,
                             canal=a.canal[:60], completada=a.completada))
        self.s.flush()

    def guardar_inversion(self, version_id: uuid.UUID, inv: Inversion) -> None:
        self.s.execute(delete(DistribucionORM).where(DistribucionORM.version_id == version_id))
        self.s.merge(InversionORM(version_id=version_id, monto_total=inv.monto_total, pct_capital=inv.pct_capital,
                                  retorno_min=inv.retorno_min, retorno_max=inv.retorno_max))
        self.s.flush()
        self.s.add_all([DistribucionORM(id=uuid.uuid4(), version_id=version_id, canal=c[:60], monto=m) for c, m in inv.distribucion])
        self.s.flush()

    def guardar_promociones(self, analisis_id: uuid.UUID, ps: list[Promocion]) -> None:
        self.s.add_all([PromocionORM(id=p.id, analisis_id=analisis_id, titulo=p.titulo[:120], justificacion=p.justificacion,
                                     tipo=p.tipo, costo_estimado=p.costo_estimado, basada_en_resenas=p.basada_en_resenas)
                        for p in ps])
        self.s.flush()

    def promociones(self, analisis_id: uuid.UUID) -> list[Promocion]:
        q = select(PromocionORM).where(PromocionORM.analisis_id == analisis_id).order_by(PromocionORM.tipo, PromocionORM.titulo)
        return [Promocion(titulo=o.titulo, justificacion=o.justificacion, tipo=o.tipo, costo_estimado=o.costo_estimado,
                          basada_en_resenas=o.basada_en_resenas, id=o.id) for o in self.s.scalars(q)]

    # ------------------------------------------------------------------ megaprompt (Iteración 4A)
    def guardar_exportacion(self, e: Exportacion) -> None:
        extra = {"created_at": e.created_at} if e.created_at else {}
        self.s.add(ExportacionORM(id=e.id, plan_id=e.plan_id, version_id=e.version_id, usuario_id=e.usuario_id,
                                  ia_destino=e.ia_destino, tarea=e.tarea[:120], contenido_md=e.contenido_md, palabras=e.palabras,
                                  **extra))
        self.s.flush()
        self.s.add_all([ExportacionSeccionORM(exportacion_id=e.id, seccion=x) for x in e.secciones])
        self.s.flush()

    def exportaciones(self, usuario_id: uuid.UUID) -> list[Exportacion]:
        q = select(ExportacionORM).where(ExportacionORM.usuario_id == usuario_id).order_by(ExportacionORM.created_at.desc()).limit(50)
        out = []
        for o in self.s.scalars(q):
            secc = list(self.s.scalars(select(ExportacionSeccionORM.seccion).where(ExportacionSeccionORM.exportacion_id == o.id)))
            out.append(Exportacion(plan_id=o.plan_id, version_id=o.version_id, usuario_id=o.usuario_id, ia_destino=o.ia_destino,
                                   tarea=o.tarea, contenido_md=o.contenido_md, palabras=o.palabras, secciones=secc, id=o.id,
                                   created_at=o.created_at))
        return out


class UoWSQL:
    def __init__(self, s: Session) -> None:
        self.s = s

    def commit(self) -> None:
        self.s.commit()

    def rollback(self) -> None:
        self.s.rollback()
