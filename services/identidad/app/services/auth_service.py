"""Casos de uso de identidad: HU-001 a HU-004 y HU-027 (cuenta).
No importa FastAPI ni SQLAlchemy: se prueba con dobles en tests/unit."""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Callable

from rumbo_common.bus import Publicador
from rumbo_common.errores import ErrorDominio, conflicto, no_autenticado, no_encontrado, validacion
from rumbo_common.eventos import Evento
from rumbo_common.seguridad import Identidad, emitir

from .entidades import ROLES_REGISTRABLES, Sesion, Usuario
from .puertos import Hasher, IntentoRepo, SesionRepo, UnidadTrabajo, UsuarioRepo
from .reglas import MAX_FALLOS, VENTANA_MIN, normalizar_email, reglas_password


def _ahora() -> datetime:
    return datetime.now(timezone.utc)


class AuthService:
    def __init__(self, usuarios: UsuarioRepo, sesiones: SesionRepo, intentos: IntentoRepo, hasher: Hasher,
                 uow: UnidadTrabajo, publicador: Publicador, clave_privada: str,
                 reloj: Callable[[], datetime] = _ahora) -> None:
        self._u, self._s, self._i, self._h = usuarios, sesiones, intentos, hasher
        self._uow, self._pub, self._clave, self._reloj = uow, publicador, clave_privada, reloj

    # ------------------------------------------------------------------ HU-001
    def registrar(self, nombre: str, email: str, password: str, rol: str, acepta_terminos: bool,
                  correlation_id: uuid.UUID) -> Usuario:
        errores = []
        if rol not in ROLES_REGISTRABLES:
            errores.append({"campo": "rol", "mensaje": "Elige «Soy emprendedor» o «Soy aliado»"})
        if not acepta_terminos:
            errores.append({"campo": "acepta_terminos", "mensaje": "Debes aceptar los términos y la política de privacidad"})
        for regla in reglas_password(password):
            errores.append({"campo": "password", "mensaje": regla})
        if not nombre.strip():
            errores.append({"campo": "nombre", "mensaje": "Este dato es obligatorio"})
        if errores:
            raise validacion(errores)

        email = normalizar_email(email)
        if self._u.por_email(email):
            raise conflicto("AUTH-EMAIL", "Este correo ya está registrado")

        usuario = Usuario(email=email, password_hash=self._h.hash(password), nombre=nombre.strip(), rol=rol,
                          acepto_terminos_at=self._reloj())
        self._u.agregar(usuario)
        self._uow.commit()
        self._pub.publicar(Evento(type="UsuarioRegistrado", producer="identidad", correlation_id=correlation_id,
                                  user_id=usuario.id,
                                  data={"usuario_id": str(usuario.id), "rol": rol, "nombre": usuario.nombre}))
        return usuario

    # ------------------------------------------------------------------ HU-002
    def login(self, email: str, password: str, ip: str | None, user_agent: str | None,
              correlation_id: uuid.UUID) -> tuple[Usuario, str, datetime]:
        ahora = self._reloj()
        email = normalizar_email(email)
        usuario = self._u.por_email(email)

        if (usuario and usuario.bloqueado_hasta and usuario.bloqueado_hasta > ahora) or \
                self._i.fallos_desde(email, ahora - timedelta(minutes=VENTANA_MIN)) >= MAX_FALLOS:
            raise ErrorDominio(423, "AUTH-LOCK", "Cuenta bloqueada temporalmente",
                               f"Demasiados intentos fallidos. Intenta de nuevo en {VENTANA_MIN} minutos.")

        if not usuario or not usuario.vivo or not self._h.verificar(usuario.password_hash, password):
            self._i.registrar(email, False, ip, ahora)
            fallos = self._i.fallos_desde(email, ahora - timedelta(minutes=VENTANA_MIN))
            bloqueo = fallos >= MAX_FALLOS
            if bloqueo and usuario:
                usuario.bloqueado_hasta = ahora + timedelta(minutes=VENTANA_MIN)
                self._u.guardar(usuario)
            self._uow.commit()
            self._pub.publicar(Evento(type="LoginFallido", producer="identidad", correlation_id=correlation_id,
                                      data={"bloqueo_aplicado": bloqueo}))
            # Mismo mensaje exista o no el correo: no revela cuál de los dos falló (HU-002 esc. 2)
            raise no_autenticado("Correo o contraseña incorrectos", "AUTH-CRED")

        if usuario.estado == "bloqueado":
            raise ErrorDominio(403, "AUTH-DIS", "Cuenta desactivada", "Tu cuenta fue desactivada. Escríbenos a soporte.")

        token, jti, exp = emitir(usuario.id, usuario.rol, self._clave, ahora)
        self._s.agregar(Sesion(usuario_id=usuario.id, jti=jti, expira_at=exp, ip=ip, user_agent=(user_agent or "")[:255]))
        self._i.registrar(email, True, ip, ahora)
        self._uow.commit()
        self._pub.publicar(Evento(type="SesionIniciada", producer="identidad", correlation_id=correlation_id,
                                  user_id=usuario.id, data={"usuario_id": str(usuario.id), "rol": usuario.rol}))
        return usuario, token, exp

    # ------------------------------------------------------------------ HU-004
    def logout(self, ident: Identidad) -> None:
        self._s.revocar(ident.jti, self._reloj())
        self._uow.commit()

    def sesion_revocada(self, jti: uuid.UUID) -> bool:
        s = self._s.por_jti(jti)
        return s is None or s.revocada_at is not None

    # ------------------------------------------------------------------ HU-002/003
    def yo(self, ident: Identidad) -> Usuario:
        u = self._u.por_id(ident.usuario_id)
        if not u or not u.vivo:
            raise no_encontrado()
        return u

    # ------------------------------------------------------------------ HU-027
    def actualizar_nombre(self, ident: Identidad, nombre: str) -> Usuario:
        u = self.yo(ident)
        if not nombre.strip():
            raise validacion([{"campo": "nombre", "mensaje": "Este dato es obligatorio"}])
        u.nombre = nombre.strip()
        self._u.guardar(u)
        self._uow.commit()
        return u

    def eliminar_cuenta(self, ident: Identidad, confirmacion_email: str, correlation_id: uuid.UUID) -> None:
        u = self.yo(ident)
        if normalizar_email(confirmacion_email) != u.email:
            raise validacion([{"campo": "confirmacion_email", "mensaje": "El correo no coincide"}])
        ahora = self._reloj()
        u.estado, u.deleted_at = "eliminado", ahora
        self._u.guardar(u)
        self._s.revocar_todas(u.id, ahora)
        self._uow.commit()
        self._pub.publicar(Evento(type="UsuarioEliminado", producer="identidad", correlation_id=correlation_id,
                                  user_id=u.id, data={"usuario_id": str(u.id)}))
