"""Casos de uso del onboarding: HU-005 a HU-008 (svc-negocio).
No importa FastAPI ni SQLAlchemy: se prueba con dobles en tests/unit.

Pasos (negocio.onboarding_paso): 0 nada · 1 perfil · 2 catálogo · 3 capital y meta · 4 zona.
Cada paso exige el anterior. El onboarding termina con `completar()`, que publica OnboardingCompletado
con un snapshot de los datos (event-carried state transfer: svc-inteligencia no consulta a svc-negocio)."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Callable

from rumbo_common.bus import Publicador
from rumbo_common.errores import conflicto, no_encontrado, validacion
from rumbo_common.eventos import Evento
from rumbo_common.seguridad import Identidad, exigir_dueno

from . import reglas as R
from .entidades import EstadoOnboarding, Finanzas, Negocio, Producto, Zona
from .puertos import NegocioRepo, UnidadTrabajo

PASOS = {1: "Tu negocio", 2: "Tus productos", 3: "Tu capital y tu meta", 4: "Tu zona"}


def _ahora() -> datetime:
    return datetime.now(timezone.utc)


def _f(d: Decimal | None) -> float | None:
    return None if d is None else float(d)


class NegocioService:
    def __init__(self, repo: NegocioRepo, uow: UnidadTrabajo, publicador: Publicador,
                 reloj: Callable[[], datetime] = _ahora) -> None:
        self._r, self._uow, self._pub, self._reloj = repo, uow, publicador, reloj

    # ------------------------------------------------------------------ apoyo
    def _mio(self, ident: Identidad) -> Negocio:
        """El negocio SIEMPRE se resuelve desde el token: nunca se recibe un negocio_id del cliente (anti-IDOR)."""
        n = self._r.de_usuario(ident.usuario_id)
        if n is None and self._r.dado_de_baja(ident.usuario_id):
            # HU-027: una cuenta eliminada no revive su negocio aunque use un token aún no vencido
            raise no_encontrado("Tu cuenta fue eliminada.")
        if n is None:
            n = Negocio(id=uuid.uuid4(), usuario_id=ident.usuario_id)
            self._r.agregar(n)
        return n

    def _exigir_paso(self, n: Negocio, previo: int) -> None:
        if n.onboarding_paso < previo:
            raise conflicto("ONB-ORDEN", f"Completa primero el paso {previo} · {PASOS[previo]}.")

    def _avanzar(self, n: Negocio, paso: int, ident: Identidad, cid: uuid.UUID, campos: list[str] | None = None) -> None:
        """Guarda y, si es la primera vez que se completa el paso, publica OnboardingPasoCompletado (A-01, embudo).
        Con el onboarding ya completo, una edición (Configuración › Mi negocio, HU-027) publica NegocioActualizado."""
        nuevo = paso > n.onboarding_paso
        if nuevo:
            n.onboarding_paso = paso
        self._r.guardar(n)
        self._uow.commit()
        if nuevo:
            self._pub.publicar(Evento(type="OnboardingPasoCompletado", producer="negocio", correlation_id=cid,
                                      user_id=ident.usuario_id, data={"negocio_id": str(n.id), "paso": paso}))
        elif n.onboarding_completado_at is not None and campos:
            self._pub.publicar(Evento(type="NegocioActualizado", producer="negocio", correlation_id=cid,
                                      user_id=ident.usuario_id, data={"negocio_id": str(n.id), "campos": campos}))

    # ------------------------------------------------------------------ lectura (HU-005 esc. 3: retomar)
    def estado(self, ident: Identidad) -> EstadoOnboarding:
        n = self._mio(ident)
        self._uow.commit()
        return EstadoOnboarding(n, len(self._r.productos(n.id)), self._r.finanzas(n.id), self._r.zona(n.id))

    # ------------------------------------------------------------------ HU-005
    def guardar_perfil(self, ident: Identidad, nombre: str | None, distrito: str | None, antiguedad: str | None,
                       canales: list[str] | None, cid: uuid.UUID) -> Negocio:
        e: list[dict] = []
        nombre = R.texto(nombre, "nombre", e, 120)
        distrito = R.distrito_valido(distrito, "distrito", e)
        if antiguedad not in R.ANTIGUEDADES:
            e.append({"campo": "antiguedad", "mensaje": R.OBLIGATORIO})
        canales = sorted(set(canales or []))
        if not canales:
            e.append({"campo": "canales", "mensaje": "Elige al menos un canal"})
        elif not set(canales) <= R.CANALES:
            e.append({"campo": "canales", "mensaje": "Canal no válido"})
        if e:
            raise validacion(e)
        n = self._mio(ident)
        cambiaron = [c for c, v in (("nombre", nombre), ("distrito", distrito), ("antiguedad", antiguedad), ("canales", canales))
                     if getattr(n, c) != v]
        n.nombre, n.distrito, n.antiguedad, n.canales = nombre, distrito, antiguedad, canales
        self._avanzar(n, 1, ident, cid, cambiaron)
        return n

    # ------------------------------------------------------------------ HU-006
    def productos(self, ident: Identidad) -> list[Producto]:
        n = self._r.de_usuario(ident.usuario_id)
        return self._r.productos(n.id) if n else []

    def _validar_producto(self, nombre, costo, precio, foto_url) -> tuple[str, Decimal, Decimal, str | None]:
        e: list[dict] = []
        nombre = R.texto(nombre, "nombre", e, 120)
        costo = R.monto(costo, "costo", e, maximo=Decimal("99999999.99"))
        precio = R.monto(precio, "precio", e, estricto=True, maximo=Decimal("99999999.99"))
        foto_url = (foto_url or "").strip() or None
        if foto_url and (len(foto_url) > 500 or not foto_url.startswith(("https://", "http://"))):
            e.append({"campo": "foto_url", "mensaje": "Ingresa un enlace válido (https://…)"})
        if e:
            raise validacion(e)
        return nombre, costo, precio, foto_url

    def agregar_producto(self, ident: Identidad, nombre, costo, precio, foto_url, cid: uuid.UUID) -> Producto:
        nombre, costo, precio, foto_url = self._validar_producto(nombre, costo, precio, foto_url)
        n = self._mio(ident)
        self._exigir_paso(n, 1)
        if len(self._r.productos(n.id)) >= R.MAX_PRODUCTOS:
            raise conflicto("ONB-MAX", f"Puedes registrar hasta {R.MAX_PRODUCTOS} productos.")
        p = Producto(uuid.uuid4(), n.id, nombre, costo, precio, foto_url)
        self._r.agregar_producto(p)
        self._avanzar(n, 2, ident, cid)
        return p

    def _producto_mio(self, ident: Identidad, producto_id: uuid.UUID) -> Producto:
        """Anti-IDOR (QA-003-2): un producto de otro negocio responde 404, igual que uno inexistente."""
        n = self._r.de_usuario(ident.usuario_id)
        p = self._r.producto(producto_id)
        if p is None or n is None or p.negocio_id != n.id:
            raise no_encontrado("El producto no existe.")
        exigir_dueno(n.usuario_id, ident)
        return p

    def editar_producto(self, ident: Identidad, producto_id: uuid.UUID, nombre, costo, precio, foto_url) -> Producto:
        p = self._producto_mio(ident, producto_id)
        p.nombre, p.costo, p.precio, p.foto_url = self._validar_producto(nombre, costo, precio, foto_url)
        self._r.guardar_producto(p)
        self._uow.commit()
        return p

    def eliminar_producto(self, ident: Identidad, producto_id: uuid.UUID) -> None:
        self._producto_mio(ident, producto_id)
        self._r.eliminar_producto(producto_id, self._reloj())
        self._uow.commit()

    # ------------------------------------------------------------------ HU-007
    def guardar_finanzas(self, ident: Identidad, capital, presupuesto_mensual, objetivo: str | None,
                         cid: uuid.UUID) -> Finanzas:
        e: list[dict] = []
        capital = R.monto(capital, "capital", e)
        presupuesto = R.monto(presupuesto_mensual, "presupuesto_mensual", e)
        if objetivo not in R.OBJETIVOS:
            e.append({"campo": "objetivo", "mensaje": "Elige qué quieres lograr primero"})
        if capital is not None and presupuesto is not None and presupuesto > capital:
            e.append({"campo": "presupuesto_mensual", "mensaje": "El presupuesto no puede superar tu capital"})
        if e:
            raise validacion(e)
        n = self._mio(ident)
        self._exigir_paso(n, 2)
        if not self._r.productos(n.id):  # HU-006 esc. 3 (también en servidor)
            raise conflicto("ONB-SIN-PRODUCTOS", "Agrega al menos 1 producto.")
        f = Finanzas(capital, presupuesto, objetivo)
        antes = self._r.finanzas(n.id)
        cambiaron = [c for c in ("capital", "presupuesto_mensual", "objetivo") if antes is None or getattr(antes, c) != getattr(f, c)]
        self._r.guardar_finanzas(n.id, f)
        self._avanzar(n, 3, ident, cid, cambiaron)
        return f

    # ------------------------------------------------------------------ HU-008
    def guardar_zona(self, ident: Identidad, lat, lng, radio_km, distrito_respaldo: str | None,
                     cid: uuid.UUID) -> Zona:
        e: list[dict] = []
        try:
            radio = Decimal(str(radio_km)).quantize(Decimal("0.1"))
        except Exception:  # noqa: BLE001 - cualquier valor no numérico
            radio = None
        if radio is None or not radio.is_finite() or not (R.RADIO_MIN <= radio <= R.RADIO_MAX):
            e.append({"campo": "radio_km", "mensaje": "El radio debe estar entre 0.5 y 10 km"})
        punto = None
        if lat is not None or lng is not None:
            try:
                la, lo = Decimal(str(lat)).quantize(Decimal("0.000001")), Decimal(str(lng)).quantize(Decimal("0.000001"))
                if not (-90 <= la <= 90 and -180 <= lo <= 180):
                    raise ValueError
                punto = (la, lo)
            except Exception:  # noqa: BLE001
                e.append({"campo": "lat", "mensaje": "Ubicación no válida"})
        respaldo = None
        if distrito_respaldo:
            respaldo = R.distrito_valido(distrito_respaldo, "distrito_respaldo", e)
        elif punto is None and not any(x["campo"] == "lat" for x in e):
            e.append({"campo": "distrito_respaldo", "mensaje": "Ubica tu negocio en el mapa o escribe tu distrito"})
        if e:
            raise validacion(e)
        n = self._mio(ident)
        self._exigir_paso(n, 3)
        z = Zona(radio, punto[0] if punto else None, punto[1] if punto else None, respaldo)
        self._r.guardar_zona(n.id, z)
        self._avanzar(n, 4, ident, cid)
        return z

    # ------------------------------------------------------------------ cierre → svc-inteligencia
    def completar(self, ident: Identidad, cid: uuid.UUID) -> uuid.UUID:
        n = self._mio(ident)
        self._exigir_paso(n, 4)
        if n.onboarding_completado_at is not None:
            raise conflicto("ONB-COMPLETADO", "Tu onboarding ya está completo. Tu análisis está en curso.")
        return self._analizar(n, ident, cid, primera_vez=True)

    def reanalizar(self, ident: Identidad, cid: uuid.UUID) -> uuid.UUID:
        """HU-027 esc. 1: tras editar el negocio, un análisis y un plan nuevos con los datos actuales.
        svc-inteligencia archiva el plan anterior al recibir el nuevo OnboardingCompletado."""
        n = self._r.de_usuario(ident.usuario_id)
        if n is None or n.onboarding_completado_at is None:
            raise conflicto("ONB-INCOMPLETO", "Completa primero el perfil de tu negocio.")
        return self._analizar(n, ident, cid, primera_vez=False)

    def _analizar(self, n: Negocio, ident: Identidad, cid: uuid.UUID, primera_vez: bool) -> uuid.UUID:
        productos, f, z = self._r.productos(n.id), self._r.finanzas(n.id), self._r.zona(n.id)
        if not productos or f is None or z is None:
            raise conflicto("ONB-INCOMPLETO", "Faltan datos del onboarding.")
        if primera_vez:
            n.onboarding_completado_at = self._reloj()
            self._r.guardar(n)
            self._uow.commit()
        analisis_id = uuid.uuid4()
        snapshot = {
            "nombre": n.nombre, "rubro": n.rubro, "distrito": n.distrito, "antiguedad": n.antiguedad,
            "canales": n.canales,
            "productos": [{"nombre": p.nombre, "costo": _f(p.costo), "precio": _f(p.precio)} for p in productos],
            "capital": _f(f.capital), "presupuesto_mensual": _f(f.presupuesto_mensual), "objetivo": f.objetivo,
            "zona": {"lat": _f(z.lat), "lng": _f(z.lng), "radio_km": _f(z.radio_km), "distrito_respaldo": z.distrito_respaldo},
        }
        self._pub.publicar(Evento(type="OnboardingCompletado", producer="negocio", correlation_id=cid,
                                  user_id=ident.usuario_id,
                                  data={"negocio_id": str(n.id), "analisis_id": str(analisis_id), "snapshot": snapshot}))
        return analisis_id
