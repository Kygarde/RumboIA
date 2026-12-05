"""Implementación de MarketplaceRepo con SQLAlchemy 2 (consultas parametrizadas)."""
from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models.orm import (AliadoORM, AnuncioORM, CategoriaORM, ClienteORM, ComisionORM, EventoProcesadoORM, InteraccionORM,
                            ReglaORM, RespuestaORM, ServicioORM, SolicitudORM, TrabajoORM)
from app.services.entidades import Aliado, Anuncio, Cierre, Cliente, Respuesta, Solicitud


class MarketplaceSQL:
    def __init__(self, s: Session) -> None:
        self.s = s
        self._cat: dict[str, int] | None = None

    # ------------------------------------------------------------------ apoyo
    def _categorias(self) -> dict[str, int]:
        if self._cat is None:
            self._cat = {c.codigo: c.id for c in self.s.scalars(select(CategoriaORM))}
        return self._cat

    def _codigo(self, categoria_id: int) -> str:
        return next(k for k, v in self._categorias().items() if v == categoria_id)

    def regla(self, clave: str, defecto: Decimal) -> Decimal:
        v = self.s.scalar(select(ReglaORM.valor).where(ReglaORM.clave == clave, ReglaORM.vigente_desde <= func.now())
                          .order_by(ReglaORM.vigente_desde.desc()).limit(1))
        return Decimal(v) if v is not None else defecto

    # ------------------------------------------------------------------ aliados
    def _q_aliados(self):
        desde = (select(ServicioORM.aliado_id, func.min(ServicioORM.precio_desde).label("desde"))
                 .where(ServicioORM.activo.is_(True)).group_by(ServicioORM.aliado_id).subquery())
        return (select(AliadoORM, desde.c.desde).outerjoin(desde, desde.c.aliado_id == AliadoORM.id)
                .where(AliadoORM.deleted_at.is_(None)))

    def _aliado(self, fila) -> Aliado:
        o, desde = fila
        return Aliado(id=o.id, usuario_id=o.usuario_id, nombre_comercial=o.nombre_comercial, categoria=self._codigo(o.categoria_id),
                      distrito=o.distrito, descripcion=o.descripcion, calificacion=o.calificacion, precio_desde=desde, activo=o.activo)

    def aliados(self, categoria: str | None, texto: str | None) -> list[Aliado]:
        q = self._q_aliados().where(AliadoORM.activo.is_(True))
        if categoria:
            q = q.where(AliadoORM.categoria_id == self._categorias()[categoria])
        if texto:
            q = q.where(AliadoORM.nombre_comercial.ilike(f"%{texto}%"))
        q = q.order_by(AliadoORM.calificacion.desc().nulls_last(), AliadoORM.nombre_comercial)
        return [self._aliado(f) for f in self.s.execute(q)]

    def aliado(self, aliado_id: uuid.UUID) -> Aliado | None:
        f = self.s.execute(self._q_aliados().where(AliadoORM.id == aliado_id)).first()
        return self._aliado(f) if f else None

    def aliado_de_usuario(self, usuario_id: uuid.UUID) -> Aliado | None:
        f = self.s.execute(self._q_aliados().where(AliadoORM.usuario_id == usuario_id)).first()
        return self._aliado(f) if f else None

    def guardar_aliado(self, a: Aliado) -> None:
        o = self.s.get(AliadoORM, a.id)
        if o is None:
            self.s.add(AliadoORM(id=a.id, usuario_id=a.usuario_id, nombre_comercial=a.nombre_comercial,
                                 categoria_id=self._categorias()[a.categoria], distrito=a.distrito, descripcion=a.descripcion,
                                 calificacion=a.calificacion, activo=a.activo))
        else:
            o.nombre_comercial, o.distrito, o.activo = a.nombre_comercial, a.distrito, a.activo
            o.categoria_id = self._categorias()[a.categoria]
        self.s.flush()

    def baja_aliado(self, usuario_id: uuid.UUID, cuando: datetime) -> None:
        self.s.execute(update(AliadoORM).where(AliadoORM.usuario_id == usuario_id, AliadoORM.deleted_at.is_(None))
                       .values(deleted_at=cuando, activo=False))

    def cliente(self, usuario_id: uuid.UUID) -> Cliente | None:
        o = self.s.get(ClienteORM, usuario_id)
        return Cliente(o.usuario_id, o.negocio_id, o.nombre, o.distrito, o.rubro) if o else None

    def guardar_cliente(self, c: Cliente) -> None:
        v = dict(usuario_id=c.usuario_id, negocio_id=c.negocio_id, nombre=c.nombre, distrito=c.distrito, rubro=c.rubro)
        self.s.execute(insert(ClienteORM).values(**v).on_conflict_do_update(
            index_elements=[ClienteORM.usuario_id], set_={**{k: v[k] for k in ("negocio_id", "nombre", "distrito", "rubro")},
                                                         "updated_at": func.now()}))

    def baja_cliente(self, usuario_id: uuid.UUID) -> None:
        o = self.s.get(ClienteORM, usuario_id)
        if o:
            self.s.delete(o)

    # ------------------------------------------------------------------ solicitudes
    def agregar_solicitud(self, x: Solicitud) -> None:
        self.s.add(SolicitudORM(id=x.id, aliado_id=x.aliado_id, emprendedor_usuario_id=x.emprendedor_usuario_id,
                                negocio_id=x.negocio_id, detalle=x.detalle, fecha_deseada=x.fecha_deseada,
                                presupuesto=x.presupuesto, estado=x.estado, created_at=x.created_at))

    def _q_solicitudes(self):
        ult = (select(RespuestaORM.solicitud_id, func.max(RespuestaORM.created_at).label("t"))
               .group_by(RespuestaORM.solicitud_id).subquery())
        return (select(SolicitudORM, AliadoORM.nombre_comercial, ClienteORM.nombre, RespuestaORM, TrabajoORM.monto)
                .join(AliadoORM, AliadoORM.id == SolicitudORM.aliado_id)
                .outerjoin(ClienteORM, ClienteORM.usuario_id == SolicitudORM.emprendedor_usuario_id)
                .outerjoin(ult, ult.c.solicitud_id == SolicitudORM.id)
                .outerjoin(RespuestaORM, (RespuestaORM.solicitud_id == SolicitudORM.id) & (RespuestaORM.created_at == ult.c.t))
                .outerjoin(TrabajoORM, TrabajoORM.solicitud_id == SolicitudORM.id)
                .order_by(SolicitudORM.created_at.desc()))

    @staticmethod
    def _solicitud(f) -> Solicitud:
        o, aliado, cliente, r, monto = f
        resp = Respuesta(r.precio, r.fecha_propuesta, r.mensaje, r.created_at) if r else None
        return Solicitud(id=o.id, aliado_id=o.aliado_id, emprendedor_usuario_id=o.emprendedor_usuario_id, negocio_id=o.negocio_id,
                         detalle=o.detalle, fecha_deseada=o.fecha_deseada, presupuesto=o.presupuesto, estado=o.estado,
                         created_at=o.created_at, respuesta=resp, monto_cerrado=monto, aliado_nombre=aliado,
                         cliente_nombre=cliente or "Emprendedor")

    def solicitud(self, solicitud_id: uuid.UUID) -> Solicitud | None:
        f = self.s.execute(self._q_solicitudes().where(SolicitudORM.id == solicitud_id)).first()
        return self._solicitud(f) if f else None

    def solicitudes_de_emprendedor(self, usuario_id: uuid.UUID) -> list[Solicitud]:
        return [self._solicitud(f) for f in self.s.execute(self._q_solicitudes().where(SolicitudORM.emprendedor_usuario_id == usuario_id))]

    def solicitudes_de_aliado(self, aliado_id: uuid.UUID) -> list[Solicitud]:
        return [self._solicitud(f) for f in self.s.execute(self._q_solicitudes().where(SolicitudORM.aliado_id == aliado_id))]

    def cambiar_estado(self, solicitud_id: uuid.UUID, estado: str) -> None:
        self.s.execute(update(SolicitudORM).where(SolicitudORM.id == solicitud_id).values(estado=estado, updated_at=func.now()))

    def guardar_respuesta(self, solicitud_id: uuid.UUID, r: Respuesta) -> None:
        self.s.add(RespuestaORM(solicitud_id=solicitud_id, precio=r.precio, fecha_propuesta=r.fecha_propuesta, mensaje=r.mensaje,
                                created_at=r.created_at))

    def guardar_cierre(self, c: Cierre) -> None:
        self.s.add(TrabajoORM(id=c.trabajo_id, solicitud_id=c.solicitud_id, monto=c.monto, cerrado_at=c.cerrado_at))
        self.s.flush()
        self.s.add(ComisionORM(trabajo_id=c.trabajo_id, porcentaje=c.comision_pct, monto=c.comision_monto, created_at=c.cerrado_at))

    def cierres_de_aliado(self, aliado_id: uuid.UUID) -> list[Cierre]:
        q = (select(TrabajoORM, ComisionORM).join(ComisionORM, ComisionORM.trabajo_id == TrabajoORM.id)
             .join(SolicitudORM, SolicitudORM.id == TrabajoORM.solicitud_id).where(SolicitudORM.aliado_id == aliado_id))
        return [Cierre(t.id, t.solicitud_id, t.monto, c.porcentaje, c.monto, t.cerrado_at) for t, c in self.s.execute(q)]

    # ------------------------------------------------------------------ anuncios
    def _q_anuncios(self):
        imp = (select(InteraccionORM.anuncio_id,
                      func.count().filter(InteraccionORM.tipo == "impresion").label("imp"),
                      func.count().filter(InteraccionORM.tipo == "clic").label("cli"))
               .group_by(InteraccionORM.anuncio_id).subquery())
        return (select(AnuncioORM, AliadoORM.nombre_comercial, imp.c.imp, imp.c.cli)
                .join(AliadoORM, AliadoORM.id == AnuncioORM.aliado_id)
                .outerjoin(imp, imp.c.anuncio_id == AnuncioORM.id).where(AliadoORM.deleted_at.is_(None))
                .order_by(AnuncioORM.created_at.desc()))

    def _anuncio(self, f) -> Anuncio:
        o, aliado, imp, cli = f
        return Anuncio(id=o.id, aliado_id=o.aliado_id, titulo=o.titulo, categoria=self._codigo(o.categoria_id), distrito=o.distrito,
                       semanas=o.semanas, presupuesto=o.presupuesto, estado=o.estado, motivo_rechazo=o.motivo_rechazo,
                       aprobado_por=o.aprobado_por, inicia_at=o.inicia_at, termina_at=o.termina_at, created_at=o.created_at,
                       revisado_at=o.revisado_at, impresiones=imp or 0, clics=cli or 0, aliado_nombre=aliado)

    def agregar_anuncio(self, a: Anuncio) -> None:
        self.s.add(AnuncioORM(id=a.id, aliado_id=a.aliado_id, categoria_id=self._categorias()[a.categoria], titulo=a.titulo,
                              distrito=a.distrito, semanas=a.semanas, presupuesto=a.presupuesto, estado=a.estado, created_at=a.created_at))

    def anuncio(self, anuncio_id: uuid.UUID) -> Anuncio | None:
        f = self.s.execute(self._q_anuncios().where(AnuncioORM.id == anuncio_id)).first()
        return self._anuncio(f) if f else None

    def guardar_anuncio(self, a: Anuncio) -> None:
        o = self.s.get(AnuncioORM, a.id)
        o.estado, o.motivo_rechazo, o.aprobado_por = a.estado, a.motivo_rechazo, a.aprobado_por
        o.inicia_at, o.termina_at, o.revisado_at = a.inicia_at, a.termina_at, a.revisado_at

    def anuncios_de_aliado(self, aliado_id: uuid.UUID) -> list[Anuncio]:
        return [self._anuncio(f) for f in self.s.execute(self._q_anuncios().where(AnuncioORM.aliado_id == aliado_id))]

    def anuncios_por_estado(self, estado: str) -> list[Anuncio]:
        return [self._anuncio(f) for f in self.s.execute(self._q_anuncios().where(AnuncioORM.estado == estado))]

    def anuncios_activos(self) -> list[Anuncio]:
        q = self._q_anuncios().where(AnuncioORM.estado == "activo", AnuncioORM.termina_at > func.now())
        return [self._anuncio(f) for f in self.s.execute(q)]

    def registrar_interaccion(self, anuncio_id: uuid.UUID, tipo: str, usuario_id: uuid.UUID | None) -> None:
        self.s.add(InteraccionORM(anuncio_id=anuncio_id, tipo=tipo, usuario_id=usuario_id))

    # ------------------------------------------------------------------ idempotencia
    def registrar_evento(self, event_id: uuid.UUID) -> bool:
        r = self.s.execute(insert(EventoProcesadoORM).values(event_id=event_id).on_conflict_do_nothing()
                           .returning(EventoProcesadoORM.event_id))
        return r.first() is not None


class UoWSQL:
    def __init__(self, s: Session) -> None:
        self.s = s

    def commit(self) -> None:
        self.s.commit()
