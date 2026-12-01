"""Dobles en memoria de los puertos de svc-negocio."""
import copy


class RepoMem:
    def __init__(self):
        self.negocios, self.prods, self.fin, self.zonas, self.borrados = {}, {}, {}, {}, set()

    def de_usuario(self, uid):
        return next((copy.deepcopy(n) for n in self.negocios.values() if n.usuario_id == uid), None)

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
