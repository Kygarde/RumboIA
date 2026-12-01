import base64
import uuid
from datetime import datetime, timedelta, timezone

import pytest

from rumbo_common.errores import ErrorDominio
from rumbo_common.seguridad import cargar_pem, emitir, exigir_dueno, exigir_rol, verificar


def test_emite_y_verifica_token(llaves):
    priv, pub = llaves
    uid = uuid.uuid4()
    token, jti, exp = emitir(uid, "emprendedor", priv)
    ident = verificar(token, pub)
    assert ident.usuario_id == uid and ident.rol == "emprendedor" and ident.jti == jti
    assert exp - datetime.now(timezone.utc) <= timedelta(hours=24)


def test_token_expirado_da_mensaje_de_sesion_expirada(llaves):  # HU-004 esc. 3
    priv, pub = llaves
    token, *_ = emitir(uuid.uuid4(), "aliado", priv, ahora=datetime.now(timezone.utc) - timedelta(hours=25))
    with pytest.raises(ErrorDominio) as e:
        verificar(token, pub)
    assert e.value.status == 401 and e.value.codigo == "AUTH-EXP" and "expiró" in e.value.detalle


def test_token_firmado_con_otra_llave_es_rechazado(llaves, otras_llaves):
    token, *_ = emitir(uuid.uuid4(), "admin", otras_llaves[0])
    with pytest.raises(ErrorDominio) as e:
        verificar(token, llaves[1])
    assert e.value.status == 401


def test_sin_token_es_401(llaves):
    with pytest.raises(ErrorDominio) as e:
        verificar(None, llaves[1])
    assert e.value.status == 401


def test_rol_insuficiente_es_403(llaves):  # HU-003 esc. 3
    ident = verificar(emitir(uuid.uuid4(), "aliado", llaves[0])[0], llaves[1])
    with pytest.raises(ErrorDominio) as e:
        exigir_rol(ident, "admin")
    assert e.value.status == 403
    assert exigir_rol(ident, "aliado", "admin") is ident


def test_recurso_ajeno_responde_404_no_403(llaves):  # HU-003 esc. 2 (anti-IDOR)
    ident = verificar(emitir(uuid.uuid4(), "emprendedor", llaves[0])[0], llaves[1])
    with pytest.raises(ErrorDominio) as e:
        exigir_dueno(uuid.uuid4(), ident)
    assert e.value.status == 404
    exigir_dueno(ident.usuario_id, ident)  # el dueño sí pasa


def test_cargar_pem_acepta_base64(llaves):
    pub = llaves[1]
    assert cargar_pem(base64.b64encode(pub.encode()).decode()) == pub
    assert cargar_pem(pub.replace("\n", "\\n")) == pub
