"""Casos de uso del marketplace: HU-020 (cotizaciones), HU-021 (panel del aliado) y la entrada por eventos.
Sin FastAPI ni SQLAlchemy: se prueba con dobles en tests/unit.

Flujo de una solicitud: pendiente → respondida (aliado da precio y fecha) → aceptada (emprendedor) → cerrada
(aliado registra el monto; se calcula la comisión RN-01 con el % vigente y se copia al trabajo)."""
from __future__ import annotations

import uuid
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from typing import Callable

from rumbo_common.bus import Publicador
from rumbo_common.errores import ErrorDominio, conflicto, no_encontrado, validacion
from rumbo_common.eventos import Evento
from rumbo_common.seguridad import Identidad

from . import reglas as R
from .entidades import Aliado, Cierre, Cliente, Panel, Respuesta, Solicitud
from .puertos import MarketplaceRepo, UnidadTrabajo

LIMA = timezone(timedelta(hours=-5))


def _ahora() -> datetime:
    return datetime.now(timezone.utc)


def no_disponible() -> ErrorDominio:
    return ErrorDominio(409, "MKT-NO-DISP", "Aliado no disponible", "Este aliado no está disponible")   # HU-020 esc. 3


class MarketplaceService:
    def __init__(self, repo: MarketplaceRepo, uow: UnidadTrabajo, publicador: Publicador,
                 reloj: Callable[[], datetime] = _ahora) -> None:
        self._r, self._uow, self._pub, self._reloj = repo, uow, publicador, reloj

    # ================================================================== HU-020: buscar y cotizar
    def buscar(self, categoria: str | None, texto: str | None) -> list[Aliado]:
        if categoria and categoria not in R.CATEGORIAS:
            raise validacion([{"campo": "categoria", "mensaje": "Categoría desconocida"}])
        return self._r.aliados(categoria, (texto or "").strip() or None)

    def aliado(self, aliado_id: uuid.UUID) -> Aliado:
        a = self._r.aliado(aliado_id)
        if a is None:
            raise no_encontrado()
        return a

    def solicitar(self, ident: Identidad, aliado_id: uuid.UUID, detalle: str, fecha_deseada: date | None,
                  presupuesto: Decimal | None, cid: uuid.UUID) -> Solicitud:
        hoy = self._reloj().astimezone(LIMA).date()
        err = R.errores_solicitud(detalle, fecha_deseada, presupuesto, hoy)
        if err:
            raise validacion(err)
        a = self._r.aliado(aliado_id)
        if a is None:
            raise no_encontrado()
        if not a.activo:
            raise no_disponible()
        cliente = self._r.cliente(ident.usuario_id)
        if cliente is None:
            raise conflicto("MKT-SIN-NEGOCIO", "Completa el perfil de tu negocio para pedir cotizaciones.")
        s = Solicitud(aliado_id=a.id, emprendedor_usuario_id=ident.usuario_id, negocio_id=cliente.negocio_id,
                      detalle=detalle.strip(), fecha_deseada=fecha_deseada,
                      presupuesto=R.dinero(presupuesto) if presupuesto is not None else None,
                      created_at=self._reloj(), aliado_nombre=a.nombre_comercial, cliente_nombre=cliente.nombre)
        self._r.agregar_solicitud(s)
        self._uow.commit()
        self._pub.publicar(Evento(type="CotizacionSolicitada", producer="marketplace", correlation_id=cid, user_id=ident.usuario_id,
                                  data={"solicitud_id": str(s.id), "aliado_id": str(a.id), "negocio_id": str(cliente.negocio_id)}))
        return s

    # ================================================================== lectura con anti-IDOR
    def mis_solicitudes(self, ident: Identidad) -> list[Solicitud]:
        if ident.rol == "aliado":
            return self._r.solicitudes_de_aliado(self._mi_aliado(ident).id)
        return self._r.solicitudes_de_emprendedor(ident.usuario_id)

    def solicitud(self, ident: Identidad, solicitud_id: uuid.UUID) -> Solicitud:
        """Solo la ven su emprendedor y su aliado: para cualquier otro no existe (404, HU-021 esc. 3)."""
        s = self._r.solicitud(solicitud_id)
        if s is None:
            raise no_encontrado()
        if ident.rol == "aliado":
            a = self._r.aliado_de_usuario(ident.usuario_id)
            if a is None or s.aliado_id != a.id:
                raise no_encontrado()
        elif s.emprendedor_usuario_id != ident.usuario_id:
            raise no_encontrado()
        return s

    def mi_aliado(self, ident: Identidad) -> Aliado:
        return self._mi_aliado(ident)

    def _mi_aliado(self, ident: Identidad) -> Aliado:
        a = self._r.aliado_de_usuario(ident.usuario_id)
        if a is None:
            raise ErrorDominio(404, "MKT-SIN-PERFIL", "Sin perfil de aliado", "Tu perfil de aliado aún no está listo.")
        return a

    def _mover(self, s: Solicitud, accion: str) -> str:
        origen, destino = R.TRANSICIONES[accion]
        if s.estado not in origen:
            raise conflicto("MKT-ESTADO", f"La solicitud está «{s.estado}» y no admite esta acción.")
        return destino

    # ================================================================== HU-021: responder, aceptar, cerrar
    def responder(self, ident: Identidad, solicitud_id: uuid.UUID, precio: Decimal, fecha: date | None,
                  mensaje: str | None) -> Solicitud:
        s = self.solicitud(ident, solicitud_id)
        if ident.rol != "aliado":
            raise no_encontrado()
        if precio is None or precio <= 0:
            raise validacion([{"campo": "precio", "mensaje": "Ingresa un precio mayor a 0"}])
        s.estado = self._mover(s, "responder")
        s.respuesta = Respuesta(precio=R.dinero(precio), fecha_propuesta=fecha, mensaje=(mensaje or "").strip() or None,
                                created_at=self._reloj())
        self._r.guardar_respuesta(s.id, s.respuesta)
        self._r.cambiar_estado(s.id, s.estado)
        self._uow.commit()
        return s

    def aceptar(self, ident: Identidad, solicitud_id: uuid.UUID) -> Solicitud:
        s = self.solicitud(ident, solicitud_id)
        if ident.rol != "emprendedor":
            raise no_encontrado()
        s.estado = self._mover(s, "aceptar")
        self._r.cambiar_estado(s.id, s.estado)
        self._uow.commit()
        return s

    def cerrar(self, ident: Identidad, solicitud_id: uuid.UUID, monto: Decimal, cid: uuid.UUID) -> Cierre:
        s = self.solicitud(ident, solicitud_id)
        if ident.rol != "aliado":
            raise no_encontrado()
        if monto is None or monto <= 0:
            raise validacion([{"campo": "monto", "mensaje": "Ingresa un monto mayor a 0"}])
        s.estado = self._mover(s, "cerrar")
        pct = self._r.regla("comision_pct", R.COMISION_PCT)
        m = R.dinero(monto)
        c = Cierre(trabajo_id=uuid.uuid4(), solicitud_id=s.id, monto=m, comision_pct=pct,
                   comision_monto=R.comision(m, pct), cerrado_at=self._reloj())
        self._r.guardar_cierre(c)
        self._r.cambiar_estado(s.id, s.estado)
        self._uow.commit()
        self._pub.publicar(Evento(type="TrabajoCerrado", producer="marketplace", correlation_id=cid, user_id=ident.usuario_id,
                                  data={"trabajo_id": str(c.trabajo_id), "aliado_id": str(s.aliado_id), "monto": float(c.monto),
                                        "comision_pct": float(c.comision_pct), "comision_monto": float(c.comision_monto)}))
        return c

    # ================================================================== HU-021: panel (pantalla 20)
    def panel(self, ident: Identidad) -> Panel:
        a = self._mi_aliado(ident)
        ahora = self._reloj()
        solicitudes = self._r.solicitudes_de_aliado(a.id)
        cierres = self._r.cierres_de_aliado(a.id)
        del_mes = [c for c in cierres if R.mismo_mes(c.cerrado_at.astimezone(LIMA), ahora.astimezone(LIMA))]
        anuncios = self._r.anuncios_de_aliado(a.id)
        activo = next((x for x in anuncios if x.estado == "activo" and x.termina_at and x.termina_at > ahora), None)
        avisos = []
        for x in anuncios:   # la «notificación» de la revisión (HU-024 esc. 1): aparece 7 días en el panel
            if x.revisado_at and ahora - x.revisado_at < timedelta(days=7):
                if x.estado == "activo":
                    avisos.append(f"Tu anuncio «{x.titulo}» fue aprobado y ya se muestra.")
                elif x.estado == "rechazado":
                    avisos.append(f"Tu anuncio «{x.titulo}» fue rechazado: {x.motivo_rechazo}")
        return Panel(solicitudes_nuevas=sum(1 for s in solicitudes if s.estado == "pendiente"),
                     trabajos_cerrados=len(cierres),
                     ingresos_mes=R.dinero(sum((c.monto for c in del_mes), Decimal(0))),
                     comision_mes=R.dinero(sum((c.comision_monto for c in del_mes), Decimal(0))),
                     anuncio_activo=activo, avisos=avisos)

    # ================================================================== entrada por eventos (worker)
    def recibir(self, ev: Evento) -> bool:
        """Devuelve True si el evento cambió algo. Idempotente por event_id."""
        if ev.type not in ("UsuarioRegistrado", "UsuarioEstadoCambiado", "UsuarioEliminado", "OnboardingCompletado"):
            return False
        if not self._r.registrar_evento(ev.event_id):
            return False
        d, cambio = ev.data, False
        if ev.type == "UsuarioRegistrado" and d.get("rol") == "aliado":
            uid = uuid.UUID(d["usuario_id"])
            if self._r.aliado_de_usuario(uid) is None:
                # Perfil inicial: el aliado completa categoría y distrito después (fuera del alcance de la 4B)
                self._r.guardar_aliado(Aliado(id=uuid.uuid4(), usuario_id=uid, nombre_comercial=d["nombre"][:120],
                                              categoria="otros", distrito="Lima"))
                cambio = True
        elif ev.type == "UsuarioEstadoCambiado" and d.get("rol") == "aliado":
            a = self._r.aliado_de_usuario(uuid.UUID(d["usuario_id"]))
            if a is not None:
                a.activo = d["estado"] == "activo"
                self._r.guardar_aliado(a)
                cambio = True
        elif ev.type == "UsuarioEliminado":
            uid = uuid.UUID(d["usuario_id"])
            self._r.baja_aliado(uid, ev.occurred_at)
            self._r.baja_cliente(uid)
            cambio = True
        elif ev.type == "OnboardingCompletado" and ev.user_id:
            snap = d.get("snapshot") or {}
            self._r.guardar_cliente(Cliente(usuario_id=ev.user_id, negocio_id=uuid.UUID(d["negocio_id"]),
                                            nombre=(snap.get("nombre") or "Mi negocio")[:120],
                                            distrito=snap.get("distrito") or "", rubro=snap.get("rubro")))
            cambio = True
        self._uow.commit()
        return cambio
