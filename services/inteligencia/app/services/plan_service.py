"""Casos de uso del plan: HU-013 a HU-016 (svc-inteligencia). Sin FastAPI ni SQLAlchemy: se prueba con dobles.

Flujo:
1. Al terminar el análisis (worker o BackgroundTasks) se llama a generar_inicial(): crea el plan en «borrador»,
   pide a la IA la versión 1 y las promociones. También existe POST /planes para análisis que no tienen plan.
2. «¿Te parece este plan?»: aprobar() publica PlanAprobado; ajustar y regenerar crean una versión nueva en segundo
   plano (202 + polling) y respetan el límite diario de RN-04.
3. La inversión (HU-015) se calcula con reglas a partir de las acciones de la versión vigente (tope RN-03)."""
from __future__ import annotations

import logging
import time
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from statistics import mean
from typing import Callable

from rumbo_common.bus import Publicador
from rumbo_common.errores import ErrorDominio, conflicto, no_encontrado, validacion
from rumbo_common.eventos import Evento
from rumbo_common.seguridad import Identidad, exigir_dueno

from . import prompts
from . import reglas as R
from . import reglas_plan as RP
from .analisis_service import AnalisisService
from .entidades import Accion, Analisis, Estrategia, LlamadaIA, Plan, Promocion, VersionPlan
from .puertos import AnalisisRepo, PlanRepo, ProveedorIA, UnidadTrabajo

log = logging.getLogger("rumbo.inteligencia.plan")

ERR_IA = "PLN-IA"


def _ahora() -> datetime:
    return datetime.now(timezone.utc)


class PlanService:
    def __init__(self, analisis: AnalisisRepo, planes: PlanRepo, uow: UnidadTrabajo, publicador: Publicador,
                 ia: ProveedorIA, reloj: Callable[[], datetime] = _ahora) -> None:
        self._a, self._p, self._uow, self._pub, self._ia, self._reloj = analisis, planes, uow, publicador, ia, reloj

    # ================================================================== generación
    def generar_inicial(self, analisis_id: uuid.UUID, cid: uuid.UUID) -> Plan | None:
        """Idempotente: un plan por análisis. Solo si el análisis terminó con competidores (hay 4P)."""
        a = self._a.por_id(analisis_id)
        if a is None or a.estado != "completado" or a.competidores == 0:
            return None
        plan = self._p.plan_de_analisis(analisis_id)
        if plan is not None and plan.version_actual > 0:
            return plan
        if plan is None:
            plan = self._crear(a)
        if not self._p.promociones(a.id):
            self._generar_promociones(a, cid)
        return self._generar(plan, "generado", set(), None, cid)

    def _crear(self, a: Analisis) -> Plan:
        plan = Plan(id=uuid.uuid4(), usuario_id=a.usuario_id, negocio_id=a.negocio_id, analisis_id=a.id,
                    generando_desde=self._reloj(), created_at=self._reloj())
        self._p.agregar_plan(plan)
        self._p.archivar_otros(a.usuario_id, plan.id)   # el plan vigente es siempre el del último análisis
        self._uow.commit()
        return plan

    def ejecutar_generacion(self, plan_id: uuid.UUID, origen: str, ajustes: list[str], comentario: str | None,
                            cid: uuid.UUID) -> Plan | None:
        """Lo corre BackgroundTasks después de solicitar un ajuste o una regeneración."""
        plan = self._p.plan_por_id(plan_id)
        if plan is None:
            return None
        if plan.version_actual == 0:
            a = self._a.por_id(plan.analisis_id)
            if a is not None and not self._p.promociones(a.id):
                self._generar_promociones(a, cid)
        return self._generar(plan, origen, set(ajustes), comentario, cid)

    def _generar(self, plan: Plan, origen: str, ajustes: set[str], comentario: str | None, cid: uuid.UUID) -> Plan:
        a = self._a.por_id(plan.analisis_id)
        anterior = self._p.version(plan.id, plan.version_actual) if plan.version_actual else None
        efectivos = set(ajustes) | RP.interpretar_comentario(comentario)
        snap = a.snapshot
        tope = RP.tope_inversion(snap.get("capital"), snap.get("presupuesto_mensual"))
        limite = RP.limite_acciones(tope, efectivos)
        numero = plan.version_actual + 1
        ctx = self._contexto(a, tope, limite, efectivos, comentario, numero, anterior)
        leido = None
        for intento in (1, 2):   # mismo criterio que el 4P: 1 reintento si la IA responde algo inválido
            texto = self._pedir(a, "plan", prompts.plan(ctx), {**ctx, "intento_ia": intento}, cid,
                                lambda t: RP.leer_plan(t, efectivos))
            if texto is not None:
                leido = texto
                break
        plan = self._p.plan_por_id(plan.id) or plan
        plan.generando_desde = None
        if leido is None:
            plan.error_codigo = ERR_IA
            self._p.guardar_plan(plan)
            self._uow.commit()
            return plan

        objetivo, pedidos, estrategias, acciones = leido
        v = VersionPlan(plan_id=plan.id, numero=numero, origen=origen, objetivo=objetivo, pedidos_meta=pedidos,
                        motivo_ajuste=self._motivo(ajustes, comentario) if origen == "ajustado" else None,
                        created_at=self._reloj())
        por_p = {}
        for p, d in estrategias:
            e = Estrategia(p=p, descripcion=d)
            v.estrategias.append(e)
            por_p[p] = e.id
        v.acciones = RP.acotar_costos([Accion(descripcion=x["descripcion"].strip(), semana=x["semana"],
                                              costo_estimado=RP.soles(round(x["costo_estimado"])), canal=x["canal"].strip(),
                                              p=x["p"], estrategia_id=por_p[x["p"]]) for x in acciones], limite)
        # Las promociones que el emprendedor ya había agregado se conservan si caben en el tope (HU-016 esc. 2)
        if anterior:
            usado = sum((x.costo_estimado for x in v.acciones), Decimal(0))
            for x in anterior.acciones:
                if x.promocion_id and usado + x.costo_estimado <= tope:
                    v.acciones.append(Accion(descripcion=x.descripcion, semana=x.semana, costo_estimado=x.costo_estimado,
                                             canal=x.canal, p="promocion", promocion_id=x.promocion_id))
                    usado += x.costo_estimado
        v.acciones.sort(key=lambda x: (x.semana, x.p))
        v.inversion = RP.inversion(v.acciones, snap.get("capital"))
        self._p.agregar_version(v)
        plan.version_actual, plan.estado, plan.aprobado_at, plan.error_codigo = numero, "borrador", None, None
        self._p.guardar_plan(plan)
        self._uow.commit()
        self._pub.publicar(Evento(type="PlanGenerado", producer="inteligencia", correlation_id=cid, user_id=plan.usuario_id,
                                  data={"plan_id": str(plan.id), "negocio_id": str(plan.negocio_id), "version": numero,
                                        "origen": origen}))
        return plan

    @staticmethod
    def _motivo(ajustes: set[str], comentario: str | None) -> str:
        etiquetas = {"menos_presupuesto": "Menos presupuesto", "mas_rapido": "Más rápido", "sin_delivery": "Sin delivery",
                     "otro_objetivo": "Otro objetivo"}
        partes = [etiquetas[x] for x in RP.AJUSTES if x in ajustes]
        if comentario:
            partes.append(f"«{comentario.strip()}»")
        return " · ".join(partes)[:500]

    def _contexto(self, a: Analisis, tope: Decimal, limite: Decimal, ajustes: set[str], comentario: str | None,
                  numero: int, anterior: VersionPlan | None) -> dict:
        snap = a.snapshot
        cs = self._a.competidores(a.id)
        precio = R.precio_promedio(snap.get("productos", []))
        pos = R.calcular_posicion(precio, cs)
        base = AnalisisService._contexto_4p(snap, cs, precio, pos)
        diag = self._a.diagnostico(a.id)
        mes = self._reloj().astimezone(RP.LIMA).month
        return {
            **base, "radio_km": float(a.radio_km), "objetivo_onboarding": snap.get("objetivo"),
            "diagnostico": {d.p: d.puntaje for d in diag},
            "hallazgos_clave": {d.p: d.hallazgos[0].texto for d in diag if d.hallazgos},
            "tope_inversion": float(tope), "limite_acciones": float(limite),
            "mes": RP.MESES[mes - 1], "mes_numero": mes, "ajustes": sorted(ajustes), "comentario": (comentario or "").strip(),
            "variante": numero,
            "version_anterior": None if anterior is None else {
                "objetivo": anterior.objetivo, "estrategias": [{"p": e.p, "descripcion": e.descripcion} for e in anterior.estrategias]},
        }

    def _generar_promociones(self, a: Analisis, cid: uuid.UUID) -> None:
        """HU-016. Si falla no bloquea el plan: la pantalla muestra el estado vacío."""
        snap = a.snapshot
        cs = self._a.competidores(a.id)
        precio = R.precio_promedio(snap.get("productos", []))
        pos = R.calcular_posicion(precio, cs)
        base = AnalisisService._contexto_4p(snap, cs, precio, pos)
        resenas = RP.hay_resenas(cs)
        candidatos = [c for c in cs if c.amenaza in ("alta", "media") and c.calificacion is not None and (c.num_resenas or 0) > 0]
        peor = min(candidatos, key=lambda c: (c.calificacion, c.distancia_km), default=None)
        calif = [c.calificacion for c in cs if c.calificacion is not None and (c.num_resenas or 0) > 0]
        ctx = {**base, "hay_resenas": resenas, "mes_numero": self._reloj().astimezone(RP.LIMA).month,
               "calificacion_promedio_zona": round(mean(calif), 1) if calif else None,
               "competidores_mas_caros": sum(1 for c in cs if c.precio_promedio is not None and precio
                                             and float(c.precio_promedio) > precio),
               "competidor_peor_calificado": None if peor is None or not resenas else
               {"nombre": peor.nombre, "calificacion": peor.calificacion, "num_resenas": peor.num_resenas}}
        for intento in (1, 2):
            leido = self._pedir(a, "promociones", prompts.promociones(ctx), {**ctx, "intento_ia": intento}, cid, RP.leer_promociones)
            if leido is not None:
                tope = Decimal(str(snap.get("presupuesto_mensual") or 0))
                self._p.guardar_promociones(a.id, [
                    Promocion(titulo=x["titulo"].strip(), justificacion=x["justificacion"].strip(), tipo=x["tipo"],
                              costo_estimado=RP.soles(min(Decimal(str(round(x["costo_estimado"]))), tope) if tope > 0
                                                      else round(x["costo_estimado"])),
                              basada_en_resenas=resenas) for x in leido])
                self._uow.commit()
                return

    def _pedir(self, a: Analisis, tipo: str, prompt: str, ctx: dict, cid: uuid.UUID, lector):
        """Llama a la IA, valida con `lector` y registra la llamada (A-10, A-12). Devuelve None si algo falla."""
        t0 = time.perf_counter()
        resp, exito, error, leido = None, False, None, None
        try:
            resp = self._ia.generar(tipo, prompt, ctx)
            leido = lector(resp.texto)
            exito = True
        except R.RespuestaInvalida as e:
            error = f"JSON inválido: {e}"[:250]
        except Exception as e:  # noqa: BLE001 - cualquier fallo del proveedor cuenta para A-12
            error = str(e)[:250]
        ms = int((time.perf_counter() - t0) * 1000)
        modelo = getattr(resp, "modelo", None) or self._ia.modelo
        tin, tout = getattr(resp, "tokens_in", 0), getattr(resp, "tokens_out", 0)
        self._a.registrar_llamada(LlamadaIA(a.id, tipo, modelo, tin, tout, ms, exito, error))
        self._uow.commit()
        self._pub.publicar(Evento(type="LlamadaIARealizada", producer="inteligencia", correlation_id=cid, user_id=a.usuario_id,
                                  data={"tipo": tipo, "modelo": modelo, "tokens_in": tin, "tokens_out": tout,
                                        "duracion_ms": ms, "exito": exito}))
        return leido if exito else None

    # ================================================================== consultas (anti-IDOR: 404 si no es tuyo)
    def _mio(self, ident: Identidad, plan_id: uuid.UUID) -> Plan:
        p = self._p.plan_por_id(plan_id)
        if p is None or p.estado == "archivado":
            raise no_encontrado("El plan no existe.")
        exigir_dueno(p.usuario_id, ident)
        return p

    def actual(self, ident: Identidad) -> Plan:
        p = self._p.plan_actual_de_usuario(ident.usuario_id)
        if p is None:
            raise ErrorDominio(404, "PLN-SIN", "Sin plan", "Aún no tienes un plan estratégico.")
        return p

    def version_actual(self, plan: Plan) -> VersionPlan | None:
        return self._p.version(plan.id, plan.version_actual) if plan.version_actual else None

    def restantes_hoy(self, plan: Plan) -> int:
        hechas = self._p.contar_versiones(plan.id, RP.inicio_dia_lima(self._reloj()), ("ajustado", "regenerado"))
        return RP.restantes(hechas)

    def demorado(self, plan: Plan) -> bool:
        return RP.demorado(plan.generando_desde, self._reloj())

    def capital(self, plan: Plan) -> tuple[float, float]:
        a = self._a.por_id(plan.analisis_id)
        snap = a.snapshot if a else {}
        return float(snap.get("capital") or 0), float(snap.get("presupuesto_mensual") or 0)

    # ================================================================== POST /planes (análisis sin plan)
    def solicitar_inicial(self, ident: Identidad, analisis_id: uuid.UUID | None) -> tuple[Plan, bool]:
        """Devuelve (plan, hay_que_generar)."""
        a = self._a.por_id(analisis_id) if analisis_id else self._a.ultimo_de_usuario(ident.usuario_id)
        if a is None:
            raise ErrorDominio(404, "ANL-SIN", "Sin análisis", "Aún no tienes un análisis. Completa tu onboarding.")
        exigir_dueno(a.usuario_id, ident)
        if a.estado != "completado" or a.competidores == 0:
            raise conflicto("PLN-SIN-ANALISIS", "Necesitas un análisis terminado con competidores para armar tu plan.")
        plan = self._p.plan_de_analisis(a.id)
        if plan is not None and (plan.version_actual > 0 or plan.generando_desde is not None):
            return plan, False
        if plan is None:
            return self._crear(a), True
        plan.generando_desde, plan.error_codigo = self._reloj(), None
        self._p.guardar_plan(plan)
        self._uow.commit()
        return plan, True

    # ================================================================== HU-014 · «¿Te parece este plan?»
    def aprobar(self, ident: Identidad, plan_id: uuid.UUID, cid: uuid.UUID) -> Plan:
        plan = self._mio(ident, plan_id)
        if plan.generando_desde is not None:
            raise conflicto("PLN-GENERANDO", "Tu plan se está generando. Espera a que termine.")
        if plan.version_actual == 0:
            raise conflicto("PLN-SIN-VERSION", "Tu plan todavía no tiene contenido.")
        if plan.estado == "aprobado":
            raise conflicto("PLN-APROBADO", "Tu plan ya está aprobado.")
        v = self.version_actual(plan)
        ahora = self._reloj()
        plan.estado, plan.aprobado_at = "aprobado", ahora
        self._p.guardar_plan(plan)
        self._uow.commit()
        inicio = ahora.astimezone(RP.LIMA).date()
        self._pub.publicar(Evento(type="PlanAprobado", producer="inteligencia", correlation_id=cid, user_id=plan.usuario_id,
                                  data={"plan_id": str(plan.id), "negocio_id": str(plan.negocio_id), "pedidos_meta": v.pedidos_meta,
                                        "inicio": inicio.isoformat(), "fin": (inicio + timedelta(days=29)).isoformat(),
                                        "inversion_total": float(v.inversion.monto_total if v.inversion else 0),
                                        # Iteración 4A: svc-negocio arma el seguimiento (HU-019) sin consultar a inteligencia
                                        "inversion_por_semana": [float(sum((a.costo_estimado for a in v.acciones if a.semana == s),
                                                                           Decimal(0))) for s in range(1, 5)],
                                        "estrategia_principal": v.estrategias[0].descripcion if v.estrategias else None}))
        return plan

    def _puede_generar(self, plan: Plan) -> None:
        if plan.generando_desde is not None:
            raise conflicto("PLN-GENERANDO", "Tu plan se está generando. Espera a que termine.")
        if self.restantes_hoy(plan) == 0:   # RN-04
            raise ErrorDominio(429, "PLN-LIMITE", "Límite diario", "Llegaste al límite diario de regeneraciones")

    def solicitar_ajuste(self, ident: Identidad, plan_id: uuid.UUID, ajustes: list[str] | None, comentario: str | None) -> Plan:
        plan = self._mio(ident, plan_id)
        ajustes = list(dict.fromkeys(ajustes or []))
        comentario = (comentario or "").strip()
        errores = []
        if any(x not in RP.AJUSTES for x in ajustes):
            errores.append({"campo": "ajustes_rapidos", "mensaje": "Ajuste no reconocido"})
        if len(comentario) > 500:
            errores.append({"campo": "comentario", "mensaje": "Escribe hasta 500 caracteres"})
        if not ajustes and not comentario:
            errores.append({"campo": "comentario", "mensaje": "Elige un ajuste o cuéntanos qué cambiarías"})
        if errores:
            raise validacion(errores)
        if plan.version_actual == 0:
            raise conflicto("PLN-SIN-VERSION", "Tu plan todavía no tiene contenido.")
        self._puede_generar(plan)
        return self._marcar_generando(plan)

    def solicitar_regeneracion(self, ident: Identidad, plan_id: uuid.UUID) -> Plan:
        plan = self._mio(ident, plan_id)
        self._puede_generar(plan)
        return self._marcar_generando(plan)

    def _marcar_generando(self, plan: Plan) -> Plan:
        plan.generando_desde, plan.error_codigo = self._reloj(), None
        self._p.guardar_plan(plan)
        self._uow.commit()
        return plan

    # ================================================================== HU-015 · inversión
    def inversion(self, ident: Identidad, plan_id: uuid.UUID):
        plan = self._mio(ident, plan_id)
        v = self.version_actual(plan)
        if v is None or v.inversion is None:
            raise ErrorDominio(404, "PLN-SIN", "Sin plan", "Tu plan todavía no tiene contenido.")
        capital, presupuesto = self.capital(plan)
        return v, RP.retorno_por_semana(v.acciones, v.inversion), RP.tope_inversion(capital, presupuesto), capital

    # ================================================================== HU-016 · promociones
    def promociones(self, ident: Identidad, analisis_id: uuid.UUID) -> tuple[list[Promocion], set[uuid.UUID]]:
        a = self._a.por_id(analisis_id)
        if a is None:
            raise no_encontrado("El análisis no existe.")
        exigir_dueno(a.usuario_id, ident)
        if a.estado != "completado":
            raise conflicto("ANL-EN-CURSO", "Tu análisis todavía no termina.")
        plan = self._p.plan_de_analisis(a.id)
        v = self.version_actual(plan) if plan else None
        agregadas = {x.promocion_id for x in (v.acciones if v else []) if x.promocion_id}
        return self._p.promociones(a.id), agregadas

    def agregar_promocion(self, ident: Identidad, plan_id: uuid.UUID, promocion_id: uuid.UUID, semana: int | None) -> Plan:
        plan = self._mio(ident, plan_id)
        if plan.generando_desde is not None:
            raise conflicto("PLN-GENERANDO", "Tu plan se está generando. Espera a que termine.")
        v = self.version_actual(plan)
        if v is None:
            raise conflicto("PLN-SIN-VERSION", "Tu plan todavía no tiene contenido.")
        promo = next((x for x in self._p.promociones(plan.analisis_id) if x.id == promocion_id), None)
        if promo is None:
            raise no_encontrado("La promoción no existe.")
        if any(x.promocion_id == promocion_id for x in v.acciones):
            raise conflicto("PLN-PROMO-REPETIDA", "Esta promoción ya está en tu plan.")
        if semana is not None and not (isinstance(semana, int) and 1 <= semana <= 4):
            raise validacion([{"campo": "semana", "mensaje": "Elige una semana del 1 al 4"}])
        capital, presupuesto = self.capital(plan)
        tope = RP.tope_inversion(capital, presupuesto)
        usado = sum((x.costo_estimado for x in v.acciones), Decimal(0))
        if usado + promo.costo_estimado > tope:
            libre = max(Decimal(0), tope - usado)
            raise validacion([{"campo": "promocion_id", "mensaje": f"Supera tu presupuesto del mes: te quedan S/ {libre:.0f}"}])
        if semana is None:   # la semana con menos acciones (las primeras ganan el empate)
            semana = min(range(1, 5), key=lambda s: (sum(1 for x in v.acciones if x.semana == s), s))
        accion = Accion(descripcion=f"Promoción: {promo.titulo}", semana=semana, costo_estimado=promo.costo_estimado,
                        canal="Promociones", p="promocion", promocion_id=promo.id)
        self._p.agregar_accion(v.id, accion)
        v.acciones.append(accion)
        v.inversion = RP.inversion(v.acciones, capital)
        self._p.guardar_inversion(v.id, v.inversion)
        self._uow.commit()
        return plan
