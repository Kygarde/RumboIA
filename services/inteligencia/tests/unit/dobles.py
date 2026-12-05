"""Dobles en memoria de los puertos de svc-inteligencia."""
import copy


class RepoMem:
    def __init__(self):
        self.eventos, self.analisis, self.comp, self.pos, self.diag, self.llamadas = set(), {}, {}, {}, {}, []

    def registrar_evento(self, eid):
        if eid in self.eventos:
            return False
        self.eventos.add(eid)
        return True

    def agregar(self, a):
        self.analisis[a.id] = copy.deepcopy(a)

    def borrar_de_usuario(self, uid):
        ids = [k for k, a in self.analisis.items() if a.usuario_id == uid]
        for k in ids:
            del self.analisis[k]
            self.limpiar_resultados(k)
        return len(ids)

    def por_id(self, aid):
        a = self.analisis.get(aid)
        return copy.deepcopy(a) if a else None

    def ultimo_de_usuario(self, uid):
        xs = [a for a in self.analisis.values() if a.usuario_id == uid]
        return copy.deepcopy(xs[-1]) if xs else None

    def guardar(self, a):
        self.analisis[a.id] = copy.deepcopy(a)

    def limpiar_resultados(self, aid):
        self.comp.pop(aid, None), self.pos.pop(aid, None), self.diag.pop(aid, None)

    def guardar_competidores(self, aid, cs):
        self.comp[aid] = copy.deepcopy(cs)

    def competidores(self, aid, amenaza=None):
        return [c for c in self.comp.get(aid, []) if amenaza in (None, c.amenaza)]

    def guardar_posicionamiento(self, aid, p):
        self.pos[aid] = p

    def posicionamiento(self, aid):
        return self.pos.get(aid)

    def guardar_diagnostico(self, aid, d):
        self.diag[aid] = d

    def diagnostico(self, aid):
        return self.diag.get(aid, [])

    def registrar_llamada(self, ll):
        self.llamadas.append(ll)


class UoWFalsa:
    def commit(self):
        pass

    def rollback(self):
        pass


class IAConRespuestas:
    """Devuelve las respuestas dadas en orden (para probar JSON inválido y reintentos)."""
    modelo = "ia-prueba"

    def __init__(self, base, diagnosticos):
        self.base, self.diagnosticos = base, list(diagnosticos)

    def generar(self, tipo, prompt, ctx):
        if tipo == "diagnostico" and self.diagnosticos:
            x = self.diagnosticos.pop(0)
            if isinstance(x, Exception):
                raise x
            from app.services.entidades import RespuestaIA
            return RespuestaIA(texto=x, modelo=self.modelo)
        return self.base.generar(tipo, prompt, ctx)


class PlanRepoMem:
    """Doble del PlanRepo (Iteración 3C)."""
    def __init__(self):
        self.planes, self.versiones, self.promos = {}, {}, {}

    def agregar_plan(self, p):
        self.planes[p.id] = copy.deepcopy(p)

    def plan_por_id(self, pid):
        p = self.planes.get(pid)
        return copy.deepcopy(p) if p else None

    def plan_de_analisis(self, aid):
        xs = [p for p in self.planes.values() if p.analisis_id == aid]
        return copy.deepcopy(xs[-1]) if xs else None

    def plan_actual_de_usuario(self, uid):
        xs = [p for p in self.planes.values() if p.usuario_id == uid and p.estado != "archivado"]
        return copy.deepcopy(xs[-1]) if xs else None

    def guardar_plan(self, p):
        self.planes[p.id] = copy.deepcopy(p)

    def archivar_otros(self, uid, excepto):
        for p in self.planes.values():
            if p.usuario_id == uid and p.id != excepto:
                p.estado, p.aprobado_at = "archivado", None

    def agregar_version(self, v):
        self.versiones[(v.plan_id, v.numero)] = copy.deepcopy(v)

    def version(self, pid, n):
        v = self.versiones.get((pid, n))
        return copy.deepcopy(v) if v else None

    def contar_versiones(self, pid, desde, origenes):
        return sum(1 for (p, _), v in self.versiones.items() if p == pid and v.origen in origenes and v.created_at >= desde)

    def _v(self, vid):
        return next(v for v in self.versiones.values() if v.id == vid)

    def agregar_accion(self, vid, a):
        self._v(vid).acciones.append(copy.deepcopy(a))

    def guardar_inversion(self, vid, inv):
        self._v(vid).inversion = copy.deepcopy(inv)

    def guardar_promociones(self, aid, ps):
        self.promos[aid] = copy.deepcopy(ps)

    def promociones(self, aid):
        return copy.deepcopy(self.promos.get(aid, []))

    def guardar_exportacion(self, e):
        self.exportaciones_ = getattr(self, "exportaciones_", []) + [copy.deepcopy(e)]

    def exportaciones(self, uid):
        xs = [e for e in getattr(self, "exportaciones_", []) if e.usuario_id == uid]
        return copy.deepcopy(sorted(xs, key=lambda e: e.created_at, reverse=True))


class IAPlan:
    """Envuelve otra IA y reemplaza las respuestas de «plan» o «promociones» por las dadas (en orden)."""
    def __init__(self, base, tipo, respuestas):
        self.base, self.tipo, self.respuestas, self.modelo = base, tipo, list(respuestas), "ia-prueba"

    def generar(self, tipo, prompt, ctx):
        if tipo == self.tipo and self.respuestas:
            x = self.respuestas.pop(0)
            if isinstance(x, Exception):
                raise x
            from app.services.entidades import RespuestaIA
            return RespuestaIA(texto=x, modelo=self.modelo)
        return self.base.generar(tipo, prompt, ctx)
