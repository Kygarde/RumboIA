"""Casos de uso de anuncios: HU-022 (crear), HU-023 (mostrar y medir) y HU-024 (moderar).
Sin FastAPI ni SQLAlchemy: se prueba con dobles en tests/unit.

RN-02: paquete semanal desde S/ 20 por semana, aprobado por el admin, máximo 2 por pantalla.
RN-05: siempre con la etiqueta «Patrocinado»; nunca cambia el análisis ni el plan (vive en otro servicio)."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Callable

from rumbo_common.bus import Publicador
from rumbo_common.errores import ErrorDominio, conflicto, no_encontrado, validacion
from rumbo_common.eventos import Evento
from rumbo_common.seguridad import Identidad

from . import reglas as R
from .entidades import Aliado, Anuncio
from .puertos import MarketplaceRepo, UnidadTrabajo


def _ahora() -> datetime:
    return datetime.now(timezone.utc)


class AnunciosService:
    def __init__(self, repo: MarketplaceRepo, uow: UnidadTrabajo, publicador: Publicador,
                 reloj: Callable[[], datetime] = _ahora) -> None:
        self._r, self._uow, self._pub, self._reloj = repo, uow, publicador, reloj

    def _mi_aliado(self, ident: Identidad) -> Aliado:
        a = self._r.aliado_de_usuario(ident.usuario_id)
        if a is None:
            raise ErrorDominio(404, "MKT-SIN-PERFIL", "Sin perfil de aliado", "Tu perfil de aliado aún no está listo.")
        return a

    def _evento(self, tipo: str, data: dict, cid: uuid.UUID, uid: uuid.UUID | None) -> None:
        self._pub.publicar(Evento(type=tipo, producer="marketplace", correlation_id=cid, user_id=uid, data=data))

    # ================================================================== HU-022
    def crear(self, ident: Identidad, titulo: str, categoria: str, distrito: str, semanas: int, presupuesto: Decimal,
              enviar: bool, cid: uuid.UUID) -> Anuncio:
        a = self._mi_aliado(ident)
        minimo = self._r.regla("anuncio_minimo_semanal", R.MINIMO_SEMANAL)
        err = R.errores_anuncio(titulo, categoria, distrito, semanas, Decimal(str(presupuesto)), minimo)
        if err:
            raise validacion(err, "Revisa los datos del anuncio.")
        x = Anuncio(aliado_id=a.id, titulo=titulo.strip(), categoria=categoria, distrito=distrito.strip(), semanas=semanas,
                    presupuesto=R.dinero(presupuesto), estado="en_revision" if enviar else "borrador",
                    created_at=self._reloj(), aliado_nombre=a.nombre_comercial)
        self._r.agregar_anuncio(x)
        self._uow.commit()
        if enviar:
            self._evento("AnuncioRevisado", {"anuncio_id": str(x.id), "resultado": "enviado"}, cid, ident.usuario_id)
        return x

    def enviar_borrador(self, ident: Identidad, anuncio_id: uuid.UUID, cid: uuid.UUID) -> Anuncio:
        x = self._propio(ident, anuncio_id)
        if x.estado != "borrador":
            raise conflicto("ANU-ESTADO", "Solo se envía a revisión un borrador.")
        x.estado = "en_revision"
        self._r.guardar_anuncio(x)
        self._uow.commit()
        self._evento("AnuncioRevisado", {"anuncio_id": str(x.id), "resultado": "enviado"}, cid, ident.usuario_id)
        return x

    def _propio(self, ident: Identidad, anuncio_id: uuid.UUID) -> Anuncio:
        a = self._mi_aliado(ident)
        x = self._r.anuncio(anuncio_id)
        if x is None or x.aliado_id != a.id:      # anti-IDOR
            raise no_encontrado()
        return x

    def mios(self, ident: Identidad) -> list[Anuncio]:
        ahora = self._reloj()
        out = self._r.anuncios_de_aliado(self._mi_aliado(ident).id)
        for x in out:   # un anuncio vencido se muestra como finalizado aunque nadie lo haya actualizado
            if x.estado == "activo" and x.termina_at and x.termina_at <= ahora:
                x.estado = "finalizado"
        return out

    # ================================================================== HU-023
    def patrocinados(self, ident: Identidad) -> list[Anuncio]:
        """Para el emprendedor: los de su zona (sale de su negocio, no de un parámetro). Sin anuncios → lista vacía."""
        cliente = self._r.cliente(ident.usuario_id)
        candidatos = [x for x in self._r.anuncios_activos() if (al := self._r.aliado(x.aliado_id)) and al.activo]
        return R.elegir_patrocinados(candidatos, cliente.distrito if cliente else None, self._reloj())

    def activos_vigentes(self) -> list[Anuncio]:
        ahora = self._reloj()
        return [x for x in self._r.anuncios_activos() if x.inicia_at and x.termina_at and x.inicia_at <= ahora < x.termina_at]

    def aliado(self, aliado_id: uuid.UUID) -> Aliado:
        a = self._r.aliado(aliado_id)
        if a is None:
            raise no_encontrado()
        return a

    def interaccion(self, ident: Identidad, anuncio_id: uuid.UUID, tipo: str, cid: uuid.UUID) -> None:
        if tipo not in ("impresion", "clic"):
            raise validacion([{"campo": "tipo", "mensaje": "Usa «impresion» o «clic»"}])
        x = self._r.anuncio(anuncio_id)
        ahora = self._reloj()
        if x is None or x.estado != "activo" or not x.termina_at or x.termina_at <= ahora:
            raise no_encontrado()
        self._r.registrar_interaccion(x.id, tipo, ident.usuario_id)
        self._uow.commit()
        self._evento("AnuncioInteraccion", {"anuncio_id": str(x.id), "tipo": tipo}, cid, ident.usuario_id)

    # ================================================================== HU-024 (moderación)
    def por_estado(self, estado: str) -> list[Anuncio]:
        if estado not in ("borrador", "en_revision", "activo", "rechazado", "finalizado"):
            raise validacion([{"campo": "estado", "mensaje": "Estado desconocido"}])
        return self._r.anuncios_por_estado(estado)

    def _en_revision(self, anuncio_id: uuid.UUID) -> Anuncio:
        x = self._r.anuncio(anuncio_id)
        if x is None:
            raise no_encontrado()
        if x.estado != "en_revision":
            raise conflicto("ANU-ESTADO", f"El anuncio está «{x.estado}»: solo se revisa uno «en revisión».")
        return x

    def aprobar(self, admin: Identidad, anuncio_id: uuid.UUID, cid: uuid.UUID) -> Anuncio:
        x = self._en_revision(anuncio_id)
        ahora = self._reloj()
        x.estado, x.aprobado_por, x.revisado_at = "activo", admin.usuario_id, ahora
        x.inicia_at, x.termina_at = R.vigencia(ahora, x.semanas)
        self._r.guardar_anuncio(x)
        self._uow.commit()
        self._evento("AnuncioRevisado", {"anuncio_id": str(x.id), "resultado": "aprobado"}, cid, admin.usuario_id)
        return x

    def rechazar(self, admin: Identidad, anuncio_id: uuid.UUID, motivo: str | None, cid: uuid.UUID) -> Anuncio:
        if not motivo or len(motivo.strip()) < 3:
            raise validacion([{"campo": "motivo", "mensaje": "Escribe el motivo del rechazo"}])   # HU-024 esc. 2
        x = self._en_revision(anuncio_id)
        x.estado, x.motivo_rechazo, x.revisado_at = "rechazado", motivo.strip(), self._reloj()
        self._r.guardar_anuncio(x)
        self._uow.commit()
        self._evento("AnuncioRevisado", {"anuncio_id": str(x.id), "resultado": "rechazado"}, cid, admin.usuario_id)
        return x
