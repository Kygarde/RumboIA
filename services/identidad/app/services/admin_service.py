"""HU-024 (parte de identidad): el admin lista usuarios y los activa o desactiva.
Sin FastAPI ni SQLAlchemy: se prueba con dobles en tests/unit."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Callable

from rumbo_common.bus import Publicador
from rumbo_common.errores import conflicto, no_encontrado, validacion
from rumbo_common.eventos import Evento
from rumbo_common.seguridad import Identidad

from .entidades import Usuario
from .puertos import SesionRepo, UnidadTrabajo, UsuarioRepo

ESTADOS_ADMIN = ("activo", "bloqueado")
ROLES_LISTABLES = ("emprendedor", "aliado", "admin")
LIMITE_MAX = 100


def _ahora() -> datetime:
    return datetime.now(timezone.utc)


class AdminUsuariosService:
    def __init__(self, usuarios: UsuarioRepo, sesiones: SesionRepo, uow: UnidadTrabajo, publicador: Publicador,
                 reloj: Callable[[], datetime] = _ahora) -> None:
        self._u, self._s, self._uow, self._pub, self._reloj = usuarios, sesiones, uow, publicador, reloj

    def listar(self, rol: str | None = None, limite: int = 20) -> list[Usuario]:
        """Últimos usuarios registrados (los eliminados no aparecen). Pantalla 22."""
        if rol is not None and rol not in ROLES_LISTABLES:
            raise validacion([{"campo": "rol", "mensaje": "Rol desconocido"}])
        return self._u.listar(rol, max(1, min(limite, LIMITE_MAX)))

    def cambiar_estado(self, admin: Identidad, usuario_id: uuid.UUID, estado: str, correlation_id: uuid.UUID) -> Usuario:
        if estado not in ESTADOS_ADMIN:
            raise validacion([{"campo": "estado", "mensaje": "Usa «activo» o «bloqueado»"}])
        u = self._u.por_id(usuario_id)
        if u is None or not u.vivo:
            raise no_encontrado()
        if u.id == admin.usuario_id or u.rol == "admin":
            raise conflicto("ADM-ADMIN", "No puedes desactivar una cuenta de administrador.")
        if u.estado == estado:
            return u                                   # idempotente: no publica de nuevo
        u.estado = estado
        if estado == "activo":
            u.bloqueado_hasta = None
        self._u.guardar(u)
        if estado == "bloqueado":
            self._s.revocar_todas(u.id, self._reloj())  # cierra sus sesiones abiertas
        self._uow.commit()
        self._pub.publicar(Evento(type="UsuarioEstadoCambiado", producer="identidad", correlation_id=correlation_id,
                                  user_id=admin.usuario_id,
                                  data={"usuario_id": str(u.id), "rol": u.rol, "estado": estado}))
        return u
