"""Casos de uso del análisis: HU-009 a HU-012 (svc-inteligencia).
No importa FastAPI ni SQLAlchemy: se prueba con dobles en tests/unit.

Flujo: OnboardingCompletado (evento) → recibir_onboarding() crea el análisis → ejecutar() corre 4 etapas
(escaneo, reseñas y amenaza, posicionamiento, diagnóstico 4P) y guarda el avance después de cada una
para que la pantalla 08 lo muestre por polling."""
from __future__ import annotations

import logging
import time
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from statistics import mean
from typing import Callable

from rumbo_common.bus import Publicador
from rumbo_common.errores import ErrorDominio, conflicto, no_encontrado, validacion
from rumbo_common.eventos import Evento
from rumbo_common.seguridad import Identidad, exigir_dueno

from . import prompts
from . import reglas as R
from .entidades import ETAPAS, Analisis, Competidor, DiagnosticoP, LlamadaIA, Posicionamiento
from .puertos import AnalisisRepo, ErrorIA, FuenteCompetencia, FuenteNoDisponible, ProveedorIA, UnidadTrabajo

log = logging.getLogger("rumbo.inteligencia")

ERR_FUENTE = "ANL-504"   # la búsqueda de competencia no respondió (HU-009 esc. 3)
ERR_IA = "ANL-IA"        # la IA respondió dos veces algo inválido (HU-012 esc. 3)
ERR_INTERNO = "ANL-500"


def _ahora() -> datetime:
    return datetime.now(timezone.utc)


class AnalisisService:
    def __init__(self, repo: AnalisisRepo, uow: UnidadTrabajo, publicador: Publicador, fuente: FuenteCompetencia,
                 ia: ProveedorIA, reloj: Callable[[], datetime] = _ahora) -> None:
        self._r, self._uow, self._pub, self._fuente, self._ia, self._reloj = repo, uow, publicador, fuente, ia, reloj

    # ================================================================== entrada por evento
    def recibir_onboarding(self, ev: Evento) -> uuid.UUID | None:
        """Idempotente: si el event_id ya se procesó, no crea otro análisis (at-least-once del bus)."""
        if not self._r.registrar_evento(ev.event_id):
            return None
        d = ev.data
        snap = d["snapshot"]
        a = Analisis(id=uuid.UUID(d["analisis_id"]), usuario_id=ev.user_id, negocio_id=uuid.UUID(d["negocio_id"]),
                     radio_km=Decimal(str(snap["zona"]["radio_km"])), snapshot=snap)
        self._r.agregar(a)
        self._uow.commit()
        return a.id

    def recibir_usuario_eliminado(self, ev: Evento) -> int:
        """HU-027 esc. 2: la cuenta se eliminó → se borran sus análisis, planes y megaprompts (contienen datos del negocio).
        Las llamadas a la IA quedan sin vínculo al análisis (A-10 y A-12 siguen siendo medibles). Idempotente."""
        if not self._r.registrar_evento(ev.event_id):
            return 0
        n = self._r.borrar_de_usuario(uuid.UUID(ev.data["usuario_id"]))
        self._uow.commit()
        return n

    # ================================================================== pipeline
    def _avanzar(self, a: Analisis, etapa: int, estado: str) -> None:
        a.etapa, a.estado = etapa, estado
        self._r.guardar(a)
        self._uow.commit()

    def _llamar_ia(self, a: Analisis, tipo: str, prompt: str, ctx: dict, cid: uuid.UUID):
        t0 = time.perf_counter()
        exito, error, resp = False, None, None
        try:
            resp = self._ia.generar(tipo, prompt, ctx)
            exito = True
            return resp
        except Exception as e:  # noqa: BLE001 - cualquier fallo del proveedor cuenta para A-12
            error = str(e)[:250]
            raise ErrorIA(error) from e
        finally:
            self._registrar(a, tipo, getattr(resp, "modelo", None) or self._ia.modelo, t0, exito, error, cid,
                            getattr(resp, "tokens_in", 0), getattr(resp, "tokens_out", 0))

    def _registrar(self, a: Analisis, tipo: str, modelo: str, t0: float, exito: bool, error: str | None,
                   cid: uuid.UUID, tin: int = 0, tout: int = 0) -> None:
        ms = int((time.perf_counter() - t0) * 1000)
        self._r.registrar_llamada(LlamadaIA(a.id, tipo, modelo, tin, tout, ms, exito, error))
        self._uow.commit()
        self._pub.publicar(Evento(type="LlamadaIARealizada", producer="inteligencia", correlation_id=cid, user_id=a.usuario_id,
                                  data={"tipo": tipo, "modelo": modelo, "tokens_in": tin, "tokens_out": tout,
                                        "duracion_ms": ms, "exito": exito}))

    def ejecutar(self, analisis_id: uuid.UUID, cid: uuid.UUID) -> Analisis:
        a = self._r.por_id(analisis_id)
        if a is None or a.estado in ("completado",):
            return a
        t0 = time.perf_counter()
        a.intentos += 1
        a.iniciado_at, a.error_codigo = self._reloj(), None
        snap = a.snapshot
        radio = float(a.radio_km)
        precio = R.precio_promedio(snap.get("productos", []))
        try:
            # ---------------------------------------------------------- 1 · escaneo
            self._avanzar(a, 0, "escaneando")
            lat, lng = R.punto_de(snap["zona"], snap.get("distrito"))
            t1 = time.perf_counter()
            try:
                crudos = self._fuente.buscar(lat, lng, radio, snap.get("rubro", "reposteria"), precio,
                                             {"intento": a.intentos, "nombre": snap.get("nombre") or ""})
                self._registrar(a, "escaneo", self._fuente.modelo, t1, True, None, cid)
            except FuenteNoDisponible as e:
                self._registrar(a, "escaneo", self._fuente.modelo, t1, False, str(e)[:250], cid)
                return self._fallar(a, ERR_FUENTE, cid)
            # Nivel de amenaza (HU-010): regla determinista con distancia, precio y calificación
            for c in crudos:
                c.amenaza = R.amenaza(c, radio, precio)
            crudos.sort(key=lambda c: ({"alta": 0, "media": 1, "baja": 2}[c.amenaza], c.distancia_km))
            self._r.guardar_competidores(a.id, crudos)
            a.fuente, a.competidores = self._fuente.nombre, len(crudos)
            self._avanzar(a, 1, "escaneando")
            if not crudos:  # HU-009 esc. 2: termina sin competidores, con la opción de ampliar el radio
                return self._completar(a, cid, t0)

            # ---------------------------------------------------------- 2 · reseñas y precios
            self._avanzar(a, 2, "analizando")

            # ---------------------------------------------------------- 3 · posicionamiento (HU-011)
            pos = R.calcular_posicion(precio, crudos)
            ctx_pos = {"negocio": snap.get("nombre"), "distrito": snap.get("distrito"), "precio_promedio_propio": precio,
                       "precio_promedio_zona": pos["precio_zona"], "competidores_con_precio": pos["con_precio"],
                       "competidores": len(crudos), "x_precio": pos["x"], "y_calidad": pos["y"],
                       "cuadrante": pos["cuadrante"], "es_referencial": pos["es_referencial"], "objetivo": snap.get("objetivo")}
            lectura = self._llamar_ia(a, "posicionamiento", prompts.posicionamiento(ctx_pos), ctx_pos, cid).texto.strip()
            self._r.guardar_posicionamiento(a.id, Posicionamiento(pos["x"], pos["y"], pos["cuadrante"], lectura[:1200],
                                                                  pos["es_referencial"], pos["puntos"]))
            self._avanzar(a, 3, "analizando")

            # ---------------------------------------------------------- 4 · diagnóstico 4P (HU-012)
            ctx_4p = self._contexto_4p(snap, crudos, precio, pos)
            diag = self._diagnosticar(a, ctx_4p, cid)
            if diag is None:
                return self._fallar(a, ERR_IA, cid)
            self._r.guardar_diagnostico(a.id, diag)
            self._avanzar(a, 4, "analizando")
            return self._completar(a, cid, t0)
        except ErrorIA:
            return self._fallar(a, ERR_IA, cid)
        except Exception:  # noqa: BLE001 - el análisis nunca queda colgado en "escaneando"
            log.exception("analisis_fallido", extra={"analisis_id": str(a.id)})
            self._uow.rollback()
            return self._fallar(a, ERR_INTERNO, cid)

    def _diagnosticar(self, a: Analisis, ctx: dict, cid: uuid.UUID) -> list[DiagnosticoP] | None:
        """HU-012 esc. 3: si la IA devuelve un formato inválido se reintenta 1 vez; luego falla."""
        for intento in (1, 2):
            t0 = time.perf_counter()
            try:
                resp = self._ia.generar("diagnostico", prompts.diagnostico(ctx), {**ctx, "intento_ia": intento,
                                                                                  "intento_analisis": a.intentos})
            except Exception as e:  # noqa: BLE001
                self._registrar(a, "diagnostico", self._ia.modelo, t0, False, str(e)[:250], cid)
                continue
            try:
                diag = R.leer_diagnostico(resp.texto)
            except R.RespuestaInvalida as e:
                self._registrar(a, "diagnostico", resp.modelo, t0, False, f"JSON inválido: {e}"[:250], cid,
                                resp.tokens_in, resp.tokens_out)
                continue
            self._registrar(a, "diagnostico", resp.modelo, t0, True, None, cid, resp.tokens_in, resp.tokens_out)
            return diag
        return None

    @staticmethod
    def _contexto_4p(snap: dict, cs: list[Competidor], precio: float | None, pos: dict) -> dict:
        productos = []
        for p in snap.get("productos", []):
            costo, pv = float(p["costo"]), float(p["precio"])
            productos.append({"nombre": p["nombre"], "costo": costo, "precio": pv,
                              "margen_pct": round((pv - costo) / pv * 100, 1) if pv else None})
        calif = [c.calificacion for c in cs if c.calificacion is not None]
        return {
            "negocio": snap.get("nombre"), "rubro": snap.get("rubro"), "distrito": snap.get("distrito"), "antiguedad": snap.get("antiguedad"),
            "canales": snap.get("canales", []), "productos": productos, "precio_promedio_propio": precio,
            "precio_promedio_zona": pos["precio_zona"], "competidores_con_precio": pos["con_precio"],
            "competidores": len(cs), "competidores_a_menos_de_1km": sum(1 for c in cs if c.distancia_km < 1),
            "amenaza_alta": sum(1 for c in cs if c.amenaza == "alta"),
            "calificacion_promedio_zona": round(mean(calif), 1) if calif else None,
            "capital": snap.get("capital"), "presupuesto_mensual": snap.get("presupuesto_mensual"),
            "objetivo": snap.get("objetivo"), "cuadrante": pos["cuadrante"],
        }

    def _completar(self, a: Analisis, cid: uuid.UUID, t0: float) -> Analisis:
        a.estado, a.completado_at = "completado", self._reloj()
        self._r.guardar(a)
        self._uow.commit()
        self._pub.publicar(Evento(type="AnalisisCompletado", producer="inteligencia", correlation_id=cid, user_id=a.usuario_id,
                                  data={"analisis_id": str(a.id), "negocio_id": str(a.negocio_id), "competidores": a.competidores,
                                        "fuente": a.fuente or self._fuente.nombre,
                                        "duracion_ms": int((time.perf_counter() - t0) * 1000)}))
        return a

    def _fallar(self, a: Analisis, codigo: str, cid: uuid.UUID) -> Analisis:
        a.estado, a.error_codigo = "fallido", codigo
        self._r.guardar(a)
        self._uow.commit()
        self._pub.publicar(Evento(type="AnalisisFallido", producer="inteligencia", correlation_id=cid, user_id=a.usuario_id,
                                  data={"analisis_id": str(a.id), "error_codigo": codigo}))
        return a

    # ================================================================== consultas (anti-IDOR: 404 si no es tuyo)
    def _mio(self, ident: Identidad, analisis_id: uuid.UUID) -> Analisis:
        a = self._r.por_id(analisis_id)
        if a is None:
            raise no_encontrado("El análisis no existe.")
        exigir_dueno(a.usuario_id, ident)
        return a

    def actual(self, ident: Identidad) -> Analisis:
        a = self._r.ultimo_de_usuario(ident.usuario_id)
        if a is None:  # HU-010 esc. 3: la web muestra el estado vacío 24
            raise ErrorDominio(404, "ANL-SIN", "Sin análisis", "Aún no tienes un análisis. Completa tu onboarding.")
        return a

    def estado(self, ident: Identidad, analisis_id: uuid.UUID) -> Analisis:
        return self._mio(ident, analisis_id)

    def _completado(self, ident: Identidad, analisis_id: uuid.UUID) -> Analisis:
        a = self._mio(ident, analisis_id)
        if a.estado != "completado":
            raise conflicto("ANL-EN-CURSO", "Tu análisis todavía no termina.")
        return a

    def competidores(self, ident: Identidad, analisis_id: uuid.UUID, amenaza: str | None) -> list[Competidor]:
        if amenaza is not None and amenaza not in ("alta", "media", "baja"):
            raise validacion([{"campo": "amenaza", "mensaje": "Usa alta, media o baja"}])
        self._completado(ident, analisis_id)
        return self._r.competidores(analisis_id, amenaza)

    def posicionamiento(self, ident: Identidad, analisis_id: uuid.UUID) -> Posicionamiento:
        self._completado(ident, analisis_id)
        p = self._r.posicionamiento(analisis_id)
        if p is None:
            raise ErrorDominio(404, "ANL-SIN-COMPETENCIA", "Sin competidores", "No hay competidores para comparar en tu radio.")
        return p

    def diagnostico(self, ident: Identidad, analisis_id: uuid.UUID) -> list[DiagnosticoP]:
        self._completado(ident, analisis_id)
        d = self._r.diagnostico(analisis_id)
        if not d:
            raise ErrorDominio(404, "ANL-SIN-COMPETENCIA", "Sin competidores", "No hay competidores para comparar en tu radio.")
        return d

    # ================================================================== acciones
    def reintentar(self, ident: Identidad, analisis_id: uuid.UUID) -> Analisis:
        """HU-009 esc. 3: «Reintentar». Los datos del onboarding siguen en el snapshot."""
        a = self._mio(ident, analisis_id)
        if a.estado != "fallido":
            raise conflicto("ANL-NO-FALLIDO", "Solo se puede reintentar un análisis que falló.")
        self._r.limpiar_resultados(a.id)
        a.estado, a.etapa, a.error_codigo, a.competidores = "pendiente", 0, None, 0
        self._r.guardar(a)
        self._uow.commit()
        return a

    def ampliar(self, ident: Identidad, analisis_id: uuid.UUID, radio_km) -> Analisis:
        """HU-009 esc. 2: «Ampliar radio» crea un análisis nuevo con el mismo snapshot y un radio mayor."""
        a = self._mio(ident, analisis_id)
        try:
            radio = Decimal(str(radio_km)).quantize(Decimal("0.1"))
        except Exception:  # noqa: BLE001
            radio = Decimal("-1")
        if not (Decimal("0.5") <= radio <= Decimal("10")) or radio <= a.radio_km:
            raise validacion([{"campo": "radio_km", "mensaje": f"Elige un radio mayor a {a.radio_km} km y de hasta 10 km"}])
        if a.estado not in ("completado", "fallido"):
            raise conflicto("ANL-EN-CURSO", "Tu análisis todavía no termina.")
        snap = {**a.snapshot, "zona": {**a.snapshot["zona"], "radio_km": float(radio)}}
        nuevo = Analisis(id=uuid.uuid4(), usuario_id=a.usuario_id, negocio_id=a.negocio_id, radio_km=radio, snapshot=snap)
        self._r.agregar(nuevo)
        self._uow.commit()
        return nuevo

    @staticmethod
    def etapas(a: Analisis) -> list[dict]:
        """Lista para la pantalla 08 con el detalle de cada etapa terminada."""
        detalle = {
            1: f"Competencia encontrada: {a.competidores} negocios" if a.competidores else
               f"No encontramos competidores en {str(a.radio_km).rstrip('0').rstrip('.').replace('.', ',')} km",
            2: "Reseñas y precios analizados",
            3: "Posicionamiento calculado",
            4: "Diagnóstico 4P listo",
        }
        out = []
        terminado = a.estado == "completado"
        for i, nombre in enumerate(ETAPAS, start=1):
            if i <= a.etapa:
                out.append({"nombre": nombre, "estado": "hecha", "detalle": detalle[i]})
            elif terminado:
                out.append({"nombre": nombre, "estado": "pendiente", "detalle": "No aplica: sin competidores"})
            elif i == a.etapa + 1 and a.estado in ("escaneando", "analizando", "pendiente"):
                out.append({"nombre": nombre, "estado": "en_curso", "detalle": f"{nombre}…"})
            else:
                out.append({"nombre": nombre, "estado": "pendiente", "detalle": ""})
        return out

    @staticmethod
    def progreso(a: Analisis) -> int:
        return 100 if a.estado == "completado" else min(95, a.etapa * 25 + (10 if a.estado in ("escaneando", "analizando") else 0))
