"""Dobles en memoria de los puertos de svc-negocio."""
import copy


class RepoMem:
    def __init__(self):
        self.negocios, self.prods, self.fin, self.zonas, self.borrados = {}, {}, {}, {}, set()
        self.de_baja = set()

    def de_usuario(self, uid):
        return next((copy.deepcopy(n) for n in self.negocios.values() if n.usuario_id == uid), None)

    def dado_de_baja(self, uid):
        return uid in self.de_baja

    def agregar(self, n):
        self.negocios[n.id] = copy.deepcopy(n)

    def guardar(self, n):
        self.negocios[n.id] = copy.deepcopy(n)

    def productos(self, nid):
        return [copy.deepcopy(p) for p in self.prods.values() if p.negocio_id == nid and p.id not in self.borrados]

    def producto(self, pid):
        p = self.prods.get(pid)
        return copy.deepcopy(p) if p and pid not in self.borrados else None

    def agregar_producto(self, p):
        self.prods[p.id] = copy.deepcopy(p)

    def guardar_producto(self, p):
        self.prods[p.id] = copy.deepcopy(p)

    def eliminar_producto(self, pid, cuando):
        self.borrados.add(pid)

    def finanzas(self, nid):
        return self.fin.get(nid)

    def guardar_finanzas(self, nid, f):
        self.fin[nid] = f

    def zona(self, nid):
        return self.zonas.get(nid)

    def guardar_zona(self, nid, z):
        self.zonas[nid] = z


class UoWFalsa:
    def __init__(self):
        self.commits = 0

    def commit(self):
        self.commits += 1


class SeguimientoMem:
    """Doble del SeguimientoRepo (Iteración 4A). Comparte los negocios del RepoMem."""
    def __init__(self, negocios_repo):
        self.n, self.eventos, self.metas, self.ventas_ = negocios_repo, set(), {}, []

    def registrar_evento(self, eid):
        if eid in self.eventos:
            return False
        self.eventos.add(eid)
        return True

    def baja_de_usuario(self, uid, cuando):
        ids = [k for k, n in self.n.negocios.items() if n.usuario_id == uid]
        for k in ids:
            del self.n.negocios[k]
        self.n.de_baja.add(uid)
        return len(ids)

    def negocio(self, nid):
        return copy.deepcopy(self.n.negocios.get(nid))

    def guardar_meta(self, m):
        self.metas[m.plan_id] = copy.deepcopy(m)

    def meta_actual(self, nid):
        xs = sorted((m for m in self.metas.values() if m.negocio_id == nid), key=lambda m: m.aprobado_at)
        return copy.deepcopy(xs[-1]) if xs else None

    def agregar_venta(self, v):
        self.ventas_.append(copy.deepcopy(v))

    def ventas(self, nid, pid):
        return [copy.deepcopy(v) for v in self.ventas_ if v.negocio_id == nid and v.plan_id == pid]
