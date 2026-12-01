"""Implementación de los puertos con SQLAlchemy 2 (consultas parametrizadas: sin inyección SQL)."""
from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from app.models.orm import CanalVentaORM, FinanzasORM, NegocioCanalORM, NegocioORM, ProductoORM, ZonaORM
from app.services.entidades import Finanzas, Negocio, Producto, Zona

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


class UoWSQL:
    def __init__(self, s: Session) -> None:
        self.s = s

    def commit(self) -> None:
        self.s.commit()
