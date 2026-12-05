"""Casos de uso del seguimiento: HU-019 (svc-negocio). Sin FastAPI ni SQLAlchemy: se prueba con dobles.

1. El worker consume `PlanAprobado` (stream de svc-inteligencia) y guarda la meta del plan (idempotente por event_id).
   Si el emprendedor reaprueba el plan tras un ajuste, la meta se actualiza: es la misma fila (plan_id).
2. El emprendedor registra ventas; cada venta cuenta como un pedido del plan vigente y publica `VentaRegistrada` (A-16).
3. `seguimiento()` arma los KPI, la serie real contra meta y la sugerencia de refuerzo (desde la semana 3, < 70%)."""
from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Callable

from rumbo_common.bus import Publicador
from rumbo_common.errores import ErrorDominio, validacion
from rumbo_common.eventos import Evento
from rumbo_common.seguridad import Identidad

from . import reglas as R
from . import reglas_seguimiento as RS
from .entidades import Meta, Producto, Venta
from .puertos import NegocioRepo, SeguimientoRepo, UnidadTrabajo


def _ahora() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class Seguimiento:
    meta: Meta
    pedidos: int
    ventas_total: Decimal
    avance_pct: float
    semana_actual: int
    terminado: bool
    inversion_a_la_fecha: Decimal
    serie: list[dict]
    sugerencia: str | None
    recientes: list[Venta]


class SeguimientoService:
    def __init__(self, negocios: NegocioRepo, repo: SeguimientoRepo, uow: UnidadTrabajo, publicador: Publicador,
                 reloj: Callable[[], datetime] = _ahora) -> None:
        self._n, self._r, self._uow, self._pub, self._reloj = negocios, repo, uow, publicador, reloj

    # ================================================================== entrada por evento
    def recibir_plan_aprobado(self, ev: Evento) -> Meta | None:
        if not self._r.registrar_evento(ev.event_id):
            return None
        d = ev.data
        n = self._r.negocio(uuid.UUID(d["negocio_id"]))
        if n is None or n.usuario_id != ev.user_id:   # negocio borrado o evento inconsistente: no se guarda nada
            self._uow.commit()
            return None
        m = Meta(plan_id=uuid.UUID(d["plan_id"]), negocio_id=n.id, pedidos_meta=int(d["pedidos_meta"]),
                 inicio=date.fromisoformat(d["inicio"]), fin=date.fromisoformat(d["fin"]),
                 inversion_total=Decimal(str(d["inversion_total"])),
                 inversion_por_semana=RS.inversion_por_semana(Decimal(str(d["inversion_total"])), d.get("inversion_por_semana")),
                 estrategia_principal=(d.get("estrategia_principal") or None), aprobado_at=ev.occurred_at)
        self._r.guardar_meta(m)
        self._uow.commit()
        return m

    def recibir_usuario_eliminado(self, ev: Evento) -> int:
        """HU-027 esc. 2: la cuenta se eliminó en svc-identidad → borrado lógico del negocio, sus productos y ventas.
        Devuelve cuántos negocios se dieron de baja (0 si el evento ya se procesó)."""
        if not self._r.registrar_evento(ev.event_id):
            return 0
        n = self._r.baja_de_usuario(uuid.UUID(ev.data["usuario_id"]), ev.occurred_at)
        self._uow.commit()
        return n

    # ================================================================== consultas
    def _meta(self, ident: Identidad) -> tuple[uuid.UUID, Meta]:
        """El negocio sale del token (anti-IDOR); sin plan aprobado no hay seguimiento."""
        n = self._n.de_usuario(ident.usuario_id)
        m = self._r.meta_actual(n.id) if n else None
        if m is None:
            raise ErrorDominio(404, "SEG-SIN-PLAN", "Sin plan aprobado", "Aprueba tu plan para registrar ventas y ver tu avance.")
        return n.id, m

    def seguimiento(self, ident: Identidad) -> Seguimiento:
        negocio_id, m = self._meta(ident)
        return self._armar(negocio_id, m)

    def _armar(self, negocio_id: uuid.UUID, m: Meta) -> Seguimiento:
        ventas = self._r.ventas(negocio_id, m.plan_id)
        hoy = RS.hoy_lima(self._reloj())
        semana = RS.semana_de(hoy, m.inicio)
        pedidos = len(ventas)
        pct = RS.avance_pct(pedidos, m.pedidos_meta)
        inversion = sum(m.inversion_por_semana[:semana], Decimal(0))
        return Seguimiento(
            meta=m, pedidos=pedidos, ventas_total=sum((v.monto for v in ventas), Decimal("0.00")), avance_pct=pct,
            semana_actual=semana, terminado=hoy > m.fin, inversion_a_la_fecha=inversion,
            serie=RS.serie([v.fecha for v in ventas], m.inicio, m.pedidos_meta, semana),
            sugerencia=RS.sugerencia(semana, pct, m.estrategia_principal),
            recientes=sorted(ventas, key=lambda v: v.fecha, reverse=True)[:5])

    # ================================================================== HU-019 esc. 1 y 3
    def registrar_venta(self, ident: Identidad, monto, producto_id: uuid.UUID | None, fecha: str | None,
                        cid: uuid.UUID) -> Seguimiento:
        e: list[dict] = []
        m_dec = R.monto(monto, "monto", e, estricto=True, maximo=Decimal("99999999.99"))
        if e:   # HU-019 esc. 3: S/ 0, negativos, letras o más de 2 decimales
            raise validacion([{"campo": "monto", "mensaje": RS.MONTO_INVALIDO}])
        negocio_id, meta = self._meta(ident)
        hoy = RS.hoy_lima(self._reloj())
        dia = hoy
        if fecha:
            try:
                dia = date.fromisoformat(str(fecha))
            except ValueError:
                raise validacion([{"campo": "fecha", "mensaje": "Ingresa una fecha válida"}]) from None
            if dia > hoy or dia < meta.inicio:
                raise validacion([{"campo": "fecha", "mensaje": "La fecha debe estar entre el inicio del plan y hoy"}])
        prod: Producto | None = None
        if producto_id is not None:
            prod = self._n.producto(producto_id)
            if prod is None or prod.negocio_id != negocio_id:   # anti-IDOR: un producto ajeno es igual a uno que no existe
                raise validacion([{"campo": "producto_id", "mensaje": "Elige un producto de tu catálogo"}])
        v = Venta(id=uuid.uuid4(), negocio_id=negocio_id, plan_id=meta.plan_id, monto=m_dec, fecha=dia,
                  producto_id=prod.id if prod else None, producto_nombre=prod.nombre if prod else None)
        self._r.agregar_venta(v)
        self._uow.commit()
        s = self._armar(negocio_id, meta)
        self._pub.publicar(Evento(type="VentaRegistrada", producer="negocio", correlation_id=cid, user_id=ident.usuario_id,
                                  data={"negocio_id": str(negocio_id), "plan_id": str(meta.plan_id), "monto": float(m_dec),
                                        "avance_pct": s.avance_pct}))
        return s
