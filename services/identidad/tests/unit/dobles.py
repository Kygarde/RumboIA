"""Dobles en memoria de los puertos (permiten probar el dominio sin BD ni red)."""
from __future__ import annotations

import uuid
from datetime import datetime

from app.services.entidades import Sesion, Usuario


class UsuariosMem:
    def __init__(self):
        self.datos: dict[uuid.UUID, Usuario] = {}

    def por_email(self, email):
        return next((u for u in self.datos.values() if u.email == email and u.deleted_at is None), None)

    def por_id(self, uid):
        return self.datos.get(uid)

    def agregar(self, u):
        self.datos[u.id] = u

    def guardar(self, u):
        self.datos[u.id] = u

    def listar(self, rol, limite):
        vivos = [u for u in self.datos.values() if u.deleted_at is None and (rol is None or u.rol == rol)]
        return list(reversed(vivos))[:limite]


class SesionesMem:
    def __init__(self):
        self.datos: dict[uuid.UUID, Sesion] = {}

    def agregar(self, s):
        self.datos[s.jti] = s

    def por_jti(self, jti):
        return self.datos.get(jti)

    def revocar(self, jti, cuando):
        if jti in self.datos:
            self.datos[jti].revocada_at = cuando

    def revocar_todas(self, uid, cuando):
        for s in self.datos.values():
            if s.usuario_id == uid and not s.revocada_at:
                s.revocada_at = cuando


class IntentosMem:
    def __init__(self):
        self.datos: list[tuple[str, bool, datetime]] = []

    def registrar(self, email, exito, ip, cuando):
        self.datos.append((email, exito, cuando))

    def fallos_desde(self, email, desde):
        return sum(1 for e, ok, t in self.datos if e == email and not ok and t >= desde)


class HasherFalso:
    def hash(self, p):
        return "h$" + p[::-1]

    def verificar(self, h, p):
        return h == "h$" + p[::-1]


class UoWFalsa:
    def __init__(self):
        self.commits = 0

    def commit(self):
        self.commits += 1
