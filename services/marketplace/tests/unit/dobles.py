"""Doble en memoria del puerto MarketplaceRepo (prueba el dominio sin BD ni red)."""
import copy
from decimal import Decimal


class RepoMem:
    def __init__(self):
        self.reglas = {}
        self.al, self.cli, self.sol, self.cierres, self.anu, self.inter, self.eventos = {}, {}, {}, [], {}, [], set()

    def regla(self, clave, defecto):
        return self.reglas.get(clave, defecto)

    def aliados(self, categoria, texto):
        return [copy.deepcopy(a) for a in self.al.values() if a.activo and (not categoria or a.categoria == categoria)
                and (not texto or texto.lower() in a.nombre_comercial.lower())]

    def aliado(self, aid):
        return copy.deepcopy(self.al.get(aid))

    def aliado_de_usuario(self, uid):
        return next((copy.deepcopy(a) for a in self.al.values() if a.usuario_id == uid), None)

    def guardar_aliado(self, a):
        self.al[a.id] = copy.deepcopy(a)

    def baja_aliado(self, uid, cuando):
        self.al = {k: a for k, a in self.al.items() if a.usuario_id != uid}

    def cliente(self, uid):
        return copy.deepcopy(self.cli.get(uid))

    def guardar_cliente(self, c):
        self.cli[c.usuario_id] = copy.deepcopy(c)

    def baja_cliente(self, uid):
        self.cli.pop(uid, None)

    def agregar_solicitud(self, s):
        self.sol[s.id] = copy.deepcopy(s)

    def solicitud(self, sid):
        return copy.deepcopy(self.sol.get(sid))

    def solicitudes_de_emprendedor(self, uid):
        return [copy.deepcopy(s) for s in self.sol.values() if s.emprendedor_usuario_id == uid]

    def solicitudes_de_aliado(self, aid):
        return [copy.deepcopy(s) for s in self.sol.values() if s.aliado_id == aid]

    def cambiar_estado(self, sid, estado):
        self.sol[sid].estado = estado

    def guardar_respuesta(self, sid, r):
        self.sol[sid].respuesta = copy.deepcopy(r)

    def guardar_cierre(self, c):
        self.cierres.append(copy.deepcopy(c))
        self.sol[c.solicitud_id].monto_cerrado = c.monto

    def cierres_de_aliado(self, aid):
        return [copy.deepcopy(c) for c in self.cierres if self.sol[c.solicitud_id].aliado_id == aid]

    def agregar_anuncio(self, a):
        self.anu[a.id] = copy.deepcopy(a)

    def anuncio(self, aid):
        x = self.anu.get(aid)
        if x is None:
            return None
        x = copy.deepcopy(x)
        x.impresiones = sum(1 for i in self.inter if i[0] == aid and i[1] == "impresion")
        x.clics = sum(1 for i in self.inter if i[0] == aid and i[1] == "clic")
        return x

    def guardar_anuncio(self, a):
        self.anu[a.id] = copy.deepcopy(a)

    def anuncios_de_aliado(self, aid):
        return [self.anuncio(k) for k, x in self.anu.items() if x.aliado_id == aid]

    def anuncios_por_estado(self, estado):
        return [self.anuncio(k) for k, x in self.anu.items() if x.estado == estado]

    def anuncios_activos(self):
        return self.anuncios_por_estado("activo")

    def registrar_interaccion(self, aid, tipo, uid):
        self.inter.append((aid, tipo, uid))

    def registrar_evento(self, eid):
        if eid in self.eventos:
            return False
        self.eventos.add(eid)
        return True


class UoWFalsa:
    def __init__(self):
        self.commits = 0

    def commit(self):
        self.commits += 1


PCT = Decimal("10")
