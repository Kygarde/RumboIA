"""Implementación de los puertos con SQLAlchemy 2 (consultas parametrizadas: sin inyección SQL)."""
from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.models.orm import IntentoLoginORM, SesionORM, UsuarioORM
from app.services.entidades import Sesion, Usuario

_CAMPOS_U = ("id", "email", "password_hash", "nombre", "rol", "estado", "acepto_terminos_at", "bloqueado_hasta", "deleted_at")


def _a_entidad(o: UsuarioORM) -> Usuario:
    return Usuario(**{c: getattr(o, c) for c in _CAMPOS_U})


class UsuariosSQL:
    def __init__(self, s: Session) -> None:
        self.s = s

    def por_email(self, email: str) -> Usuario | None:
        o = self.s.scalar(select(UsuarioORM).where(UsuarioORM.email == email, UsuarioORM.deleted_at.is_(None)))
        return _a_entidad(o) if o else None

    def por_id(self, uid: uuid.UUID) -> Usuario | None:
        o = self.s.get(UsuarioORM, uid)
        return _a_entidad(o) if o else None

    def agregar(self, u: Usuario) -> None:
        self.s.add(UsuarioORM(**{c: getattr(u, c) for c in _CAMPOS_U}))

    def guardar(self, u: Usuario) -> None:
        o = self.s.get(UsuarioORM, u.id)
        for c in _CAMPOS_U[1:]:
            setattr(o, c, getattr(u, c))

    def listar(self, rol: str | None, limite: int) -> list[Usuario]:
        q = select(UsuarioORM).where(UsuarioORM.deleted_at.is_(None))
        if rol:
            q = q.where(UsuarioORM.rol == rol)
        return [_a_entidad(o) for o in self.s.scalars(q.order_by(UsuarioORM.created_at.desc()).limit(limite))]


class SesionesSQL:
    def __init__(self, s: Session) -> None:
        self.s = s

    def agregar(self, x: Sesion) -> None:
        self.s.add(SesionORM(usuario_id=x.usuario_id, jti=x.jti, expira_at=x.expira_at, ip=x.ip, user_agent=x.user_agent))

    def por_jti(self, jti: uuid.UUID) -> Sesion | None:
        o = self.s.scalar(select(SesionORM).where(SesionORM.jti == jti))
        return Sesion(o.usuario_id, o.jti, o.expira_at, o.ip and str(o.ip), o.user_agent, o.revocada_at) if o else None

    def revocar(self, jti: uuid.UUID, cuando: datetime) -> None:
        self.s.execute(update(SesionORM).where(SesionORM.jti == jti, SesionORM.revocada_at.is_(None)).values(revocada_at=cuando))

    def revocar_todas(self, uid: uuid.UUID, cuando: datetime) -> None:
        self.s.execute(update(SesionORM).where(SesionORM.usuario_id == uid, SesionORM.revocada_at.is_(None)).values(revocada_at=cuando))


class IntentosSQL:
    def __init__(self, s: Session) -> None:
        self.s = s

    def registrar(self, email: str, exito: bool, ip: str | None, cuando: datetime) -> None:
        self.s.add(IntentoLoginORM(email=email, exito=exito, ip=ip, created_at=cuando))

    def fallos_desde(self, email: str, desde: datetime) -> int:
        self.s.flush()
        return self.s.scalar(select(func.count()).select_from(IntentoLoginORM).where(
            IntentoLoginORM.email == email, IntentoLoginORM.exito.is_(False), IntentoLoginORM.created_at >= desde)) or 0


class UoWSQL:
    def __init__(self, s: Session) -> None:
        self.s = s

    def commit(self) -> None:
        self.s.commit()
