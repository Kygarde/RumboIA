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
