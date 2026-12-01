"""Implementación de los puertos con SQLAlchemy 2 (consultas parametrizadas: sin inyección SQL)."""
from __future__ import annotations

import uuid
from decimal import Decimal

from sqlalchemy import delete, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models.orm import (AnalisisORM, CompetidorORM, DiagnosticoORM, EventoProcesadoORM, HallazgoORM, LlamadaIAORM,
                            PosicionamientoORM)
from app.services.entidades import P_ORDEN, Analisis, Competidor, DiagnosticoP, Hallazgo, LlamadaIA, Posicionamiento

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


class UoWSQL:
    def __init__(self, s: Session) -> None:
        self.s = s

    def commit(self) -> None:
        self.s.commit()

    def rollback(self) -> None:
        self.s.rollback()
