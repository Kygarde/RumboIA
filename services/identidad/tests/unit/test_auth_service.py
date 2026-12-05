"""Escenarios Gherkin de HU-001, HU-002, HU-004 y HU-027 a nivel de dominio."""
import pytest

from rumbo_common.errores import ErrorDominio
from rumbo_common.seguridad import verificar


def _registrar(c, email="ana@rumbo.pe", password="clave1234", rol="emprendedor", acepta=True):
    return c.svc.registrar("Ana Pérez", email, password, rol, acepta, c.cid)


# ---------------------------------------------------------------- HU-001
def test_QA_001_1_registro_exitoso_crea_cuenta_y_publica_evento_tras_commit(ctx):
    u = _registrar(ctx)
    assert u.rol == "emprendedor" and u.password_hash != "clave1234"
    assert ctx.uow.commits == 1
    ev = ctx.pub.eventos[0]
    assert ev.type == "UsuarioRegistrado" and ev.data["rol"] == "emprendedor" and "email" not in ev.data


def test_QA_001_2_correo_duplicado_sin_importar_mayusculas(ctx):
    _registrar(ctx)
    with pytest.raises(ErrorDominio) as e:
        _registrar(ctx, email="  ANA@Rumbo.pe ")
    assert e.value.status == 409 and e.value.detalle == "Este correo ya está registrado"
    assert len(ctx.usuarios.datos) == 1


@pytest.mark.parametrize("password, regla", [("abc12", "Al menos 8 caracteres"), ("sololetras", "Al menos un número"),
                                             ("12345678", "Al menos una letra")])
def test_QA_001_3_password_debil_indica_la_regla_que_falta(ctx, password, regla):
    with pytest.raises(ErrorDominio) as e:
        _registrar(ctx, password=password)
    assert e.value.status == 422
    assert {"campo": "password", "mensaje": regla} in e.value.errores
    assert not ctx.usuarios.datos


def test_registro_no_permite_crear_admin_ni_sin_aceptar_terminos(ctx):
    with pytest.raises(ErrorDominio) as e:
        _registrar(ctx, rol="admin", acepta=False)
    campos = {x["campo"] for x in e.value.errores}
    assert campos == {"rol", "acepta_terminos"}


# ---------------------------------------------------------------- HU-002
def test_QA_002_1_login_correcto_emite_token_con_rol_y_crea_sesion(ctx):
    _registrar(ctx, rol="aliado")
    u, token, exp = ctx.svc.login("ana@rumbo.pe", "clave1234", "1.1.1.1", "pytest", ctx.cid)
    ident = verificar(token, ctx.pub_key)
    assert ident.rol == "aliado" and ident.usuario_id == u.id
    assert ctx.svc.sesion_revocada(ident.jti) is False
    assert ctx.pub.eventos[-1].type == "SesionIniciada"


@pytest.mark.parametrize("email, password", [("ana@rumbo.pe", "incorrecta1"), ("nadie@rumbo.pe", "clave1234")])
def test_QA_002_2_credenciales_invalidas_mismo_mensaje(ctx, email, password):
    _registrar(ctx)
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.login(email, password, None, None, ctx.cid)
    assert e.value.status == 401 and e.value.detalle == "Correo o contraseña incorrectos"
    assert ctx.pub.eventos[-1].type == "LoginFallido"


def test_QA_002_3_cinco_fallos_bloquean_15_minutos(ctx):
    _registrar(ctx)
    for _ in range(5):
        with pytest.raises(ErrorDominio):
            ctx.svc.login("ana@rumbo.pe", "mala12345", None, None, ctx.cid)
    assert ctx.pub.eventos[-1].data == {"bloqueo_aplicado": True}
    # Aun con la contraseña correcta, queda bloqueado
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.login("ana@rumbo.pe", "clave1234", None, None, ctx.cid)
    assert e.value.status == 423
    # Pasados 15 minutos vuelve a entrar
    ctx.reloj.avanzar(minutes=16)
    u, token, _ = ctx.svc.login("ana@rumbo.pe", "clave1234", None, None, ctx.cid)
    assert token


def test_cuenta_desactivada_por_admin_no_entra(ctx):
    u = _registrar(ctx)
    u.estado = "bloqueado"
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.login("ana@rumbo.pe", "clave1234", None, None, ctx.cid)
    assert e.value.status == 403


# ---------------------------------------------------------------- HU-004
def test_QA_004_1_y_2_logout_revoca_el_token(ctx):
    _registrar(ctx)
    _, token, _ = ctx.svc.login("ana@rumbo.pe", "clave1234", None, None, ctx.cid)
    ident = verificar(token, ctx.pub_key)
    ctx.svc.logout(ident)
    assert ctx.svc.sesion_revocada(ident.jti) is True  # reutilizar la cookie anterior → 401


def test_QA_004_3_token_de_hace_25_horas_expira(ctx):
    _registrar(ctx)
    _, token, _ = ctx.svc.login("ana@rumbo.pe", "clave1234", None, None, ctx.cid)
    # Se emite un token con el reloj atrasado 25 h: al verificarlo con la hora real ya expiró
    ctx.reloj.avanzar(hours=-25)
    _, viejo, _ = ctx.svc.login("ana@rumbo.pe", "clave1234", None, None, ctx.cid)
    with pytest.raises(ErrorDominio) as e:
        verificar(viejo, ctx.pub_key)
    assert e.value.codigo == "AUTH-EXP"


# ---------------------------------------------------------------- HU-027 (base de cuenta)
def test_eliminar_cuenta_con_correo_incorrecto_no_elimina(ctx):
    _registrar(ctx)
    _, token, _ = ctx.svc.login("ana@rumbo.pe", "clave1234", None, None, ctx.cid)
    ident = verificar(token, ctx.pub_key)
    u = ctx.usuarios.por_email("ana@rumbo.pe")
    with pytest.raises(ErrorDominio) as e:
        ctx.svc.eliminar_cuenta(ident, "otra@rumbo.pe", ctx.cid)
    assert e.value.errores[0]["mensaje"] == "El correo no coincide"
    ctx.svc.eliminar_cuenta(ident, "ANA@rumbo.pe", ctx.cid)
    assert u.deleted_at and ctx.svc.sesion_revocada(ident.jti)
    assert ctx.pub.eventos[-1].type == "UsuarioEliminado"
    # El correo queda libre para un nuevo registro (índice único parcial)
    _registrar(ctx)
