"""Implementación de los puertos con SQLAlchemy 2 (consultas parametrizadas: sin inyección SQL)."""
from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import delete, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models.orm import (CanalVentaORM, EventoProcesadoORM, FinanzasORM, MetaPlanORM, MetaSemanaORM, NegocioCanalORM,
                            NegocioORM, ProductoORM, VentaORM, ZonaORM)
from app.services.entidades import Finanzas, Meta, Negocio, Producto, Venta, Zona

_CAMPOS_N = ("nombre", "rubro", "distrito", "antiguedad", "onboarding_paso", "onboarding_completado_at")


class NegocioSQL:
    def __init__(self, s: Session) -> None:
        self.s = s

    # -------------------------------------------------------------- negocio
    def _canales(self, negocio_id: uuid.UUID) -> list[str]:
        q = (select(CanalVentaORM.codigo).join(NegocioCanalORM, NegocioCanalORM.canal_id == CanalVentaORM.id)
             .where(NegocioCanalORM.negocio_id == negocio_id).order_by(CanalVentaORM.codigo))
        return list(self.s.scalars(q))

    def de_usuario(self, usuario_id: uuid.UUID) -> Negocio | None:
        o = self.s.scalar(select(NegocioORM).where(NegocioORM.usuario_id == usuario_id, NegocioORM.deleted_at.is_(None)))
        if o is None:
            return None
        return Negocio(id=o.id, usuario_id=o.usuario_id, canales=self._canales(o.id), **{c: getattr(o, c) for c in _CAMPOS_N})

    def dado_de_baja(self, usuario_id: uuid.UUID) -> bool:
        return self.s.scalar(select(NegocioORM.id).where(NegocioORM.usuario_id == usuario_id,
                                                         NegocioORM.deleted_at.is_not(None)).limit(1)) is not None

    def agregar(self, n: Negocio) -> None:
        self.s.add(NegocioORM(id=n.id, usuario_id=n.usuario_id, **{c: getattr(n, c) for c in _CAMPOS_N}))
        self.s.flush()

    def guardar(self, n: Negocio) -> None:
        self.s.flush()
        o = self.s.get(NegocioORM, n.id)
        for c in _CAMPOS_N:
            setattr(o, c, getattr(n, c))
        # canales: se reemplaza el conjunto (tabla puente negocio_canales)
        self.s.execute(delete(NegocioCanalORM).where(NegocioCanalORM.negocio_id == n.id))
        if n.canales:
            ids = self.s.scalars(select(CanalVentaORM.id).where(CanalVentaORM.codigo.in_(n.canales)))
            self.s.add_all([NegocioCanalORM(negocio_id=n.id, canal_id=i) for i in ids])
        self.s.flush()

    # -------------------------------------------------------------- productos
    @staticmethod
    def _prod(o: ProductoORM) -> Producto:
        return Producto(o.id, o.negocio_id, o.nombre, o.costo, o.precio, o.foto_url)

    def productos(self, negocio_id: uuid.UUID) -> list[Producto]:
        q = (select(ProductoORM).where(ProductoORM.negocio_id == negocio_id, ProductoORM.deleted_at.is_(None))
             .order_by(ProductoORM.created_at, ProductoORM.nombre))
        return [self._prod(o) for o in self.s.scalars(q)]

    def producto(self, producto_id: uuid.UUID) -> Producto | None:
        o = self.s.scalar(select(ProductoORM).where(ProductoORM.id == producto_id, ProductoORM.deleted_at.is_(None)))
        return self._prod(o) if o else None

    def agregar_producto(self, p: Producto) -> None:
        self.s.add(ProductoORM(id=p.id, negocio_id=p.negocio_id, nombre=p.nombre, costo=p.costo, precio=p.precio,
                               foto_url=p.foto_url))
        self.s.flush()

    def guardar_producto(self, p: Producto) -> None:
        self.s.execute(update(ProductoORM).where(ProductoORM.id == p.id)
                       .values(nombre=p.nombre, costo=p.costo, precio=p.precio, foto_url=p.foto_url))

    def eliminar_producto(self, producto_id: uuid.UUID, cuando: datetime) -> None:
        self.s.execute(update(ProductoORM).where(ProductoORM.id == producto_id).values(deleted_at=cuando))

    # -------------------------------------------------------------- finanzas y zona (1:1)
    def finanzas(self, negocio_id: uuid.UUID) -> Finanzas | None:
        o = self.s.get(FinanzasORM, negocio_id)
        return Finanzas(o.capital, o.presupuesto_mensual, o.objetivo) if o else None

    def guardar_finanzas(self, negocio_id: uuid.UUID, f: Finanzas) -> None:
        o = self.s.get(FinanzasORM, negocio_id) or FinanzasORM(negocio_id=negocio_id)
        o.capital, o.presupuesto_mensual, o.objetivo = f.capital, f.presupuesto_mensual, f.objetivo
        self.s.add(o)
        self.s.flush()

    def zona(self, negocio_id: uuid.UUID) -> Zona | None:
        o = self.s.get(ZonaORM, negocio_id)
        return Zona(o.radio_km, o.lat, o.lng, o.distrito_respaldo) if o else None

    def guardar_zona(self, negocio_id: uuid.UUID, z: Zona) -> None:
        o = self.s.get(ZonaORM, negocio_id) or ZonaORM(negocio_id=negocio_id)
        o.radio_km, o.lat, o.lng, o.distrito_respaldo = z.radio_km, z.lat, z.lng, z.distrito_respaldo
        self.s.add(o)
        self.s.flush()


class SeguimientoSQL:
    """Metas de planes aprobados (llegan por evento) y ventas (Iteración 4A)."""

    def __init__(self, s: Session) -> None:
        self.s = s

    def registrar_evento(self, event_id: uuid.UUID) -> bool:
        r = self.s.execute(insert(EventoProcesadoORM).values(event_id=event_id).on_conflict_do_nothing()
                           .returning(EventoProcesadoORM.event_id))
        return r.first() is not None

    def baja_de_usuario(self, usuario_id: uuid.UUID, cuando: datetime) -> int:
        ids = list(self.s.scalars(select(NegocioORM.id).where(NegocioORM.usuario_id == usuario_id, NegocioORM.deleted_at.is_(None))))
        if not ids:   # sin negocio: lápida para que un token aún vigente no cree uno nuevo
            self.s.add(NegocioORM(id=uuid.uuid4(), usuario_id=usuario_id, deleted_at=cuando))
            self.s.flush()
            return 0
        for orm in (ProductoORM, VentaORM):
            self.s.execute(update(orm).where(orm.negocio_id.in_(ids), orm.deleted_at.is_(None)).values(deleted_at=cuando))
        self.s.execute(update(NegocioORM).where(NegocioORM.id.in_(ids)).values(deleted_at=cuando))
        return len(ids)

    def negocio(self, negocio_id: uuid.UUID) -> Negocio | None:
        o = self.s.scalar(select(NegocioORM).where(NegocioORM.id == negocio_id, NegocioORM.deleted_at.is_(None)))
        return Negocio(id=o.id, usuario_id=o.usuario_id, nombre=o.nombre) if o else None

    def guardar_meta(self, m: Meta) -> None:
        """Reaprobar el mismo plan (tras un ajuste) reemplaza su meta: misma fila por plan_id."""
        valores = {"negocio_id": m.negocio_id, "pedidos_meta": m.pedidos_meta, "inicio": m.inicio, "fin": m.fin,
                   "inversion_total": m.inversion_total, "estrategia_principal": (m.estrategia_principal or None) and m.estrategia_principal[:160],
                   "aprobado_at": m.aprobado_at}
        self.s.execute(insert(MetaPlanORM).values(plan_id=m.plan_id, **valores)
                       .on_conflict_do_update(index_elements=[MetaPlanORM.plan_id], set_=valores))
        self.s.execute(delete(MetaSemanaORM).where(MetaSemanaORM.plan_id == m.plan_id))
        self.s.add_all([MetaSemanaORM(plan_id=m.plan_id, semana=i, inversion=x) for i, x in enumerate(m.inversion_por_semana, start=1)])
        self.s.flush()

    def meta_actual(self, negocio_id: uuid.UUID) -> Meta | None:
        o = self.s.scalar(select(MetaPlanORM).where(MetaPlanORM.negocio_id == negocio_id)
                          .order_by(MetaPlanORM.aprobado_at.desc()).limit(1).execution_options(populate_existing=True))
        if o is None:
            return None
        semanas = self.s.scalars(select(MetaSemanaORM.inversion).where(MetaSemanaORM.plan_id == o.plan_id).order_by(MetaSemanaORM.semana))
        return Meta(plan_id=o.plan_id, negocio_id=o.negocio_id, pedidos_meta=o.pedidos_meta, inicio=o.inicio, fin=o.fin,
                    inversion_total=o.inversion_total, inversion_por_semana=list(semanas),
                    estrategia_principal=o.estrategia_principal, aprobado_at=o.aprobado_at)

    def agregar_venta(self, v: Venta) -> None:
        self.s.add(VentaORM(id=v.id, negocio_id=v.negocio_id, producto_id=v.producto_id, plan_id=v.plan_id, monto=v.monto,
                            fecha=v.fecha))
        self.s.flush()

    def ventas(self, negocio_id: uuid.UUID, plan_id: uuid.UUID) -> list[Venta]:
        q = (select(VentaORM, ProductoORM.nombre).outerjoin(ProductoORM, ProductoORM.id == VentaORM.producto_id)
             .where(VentaORM.negocio_id == negocio_id, VentaORM.plan_id == plan_id, VentaORM.deleted_at.is_(None))
             .order_by(VentaORM.fecha, VentaORM.created_at))
        return [Venta(id=o.id, negocio_id=o.negocio_id, plan_id=o.plan_id, monto=o.monto, fecha=o.fecha,
                      producto_id=o.producto_id, producto_nombre=nombre) for o, nombre in self.s.execute(q)]


class UoWSQL:
    def __init__(self, s: Session) -> None:
        self.s = s

    def commit(self) -> None:
        self.s.commit()
