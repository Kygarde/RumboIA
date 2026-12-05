import json
import pathlib
import uuid

import pytest
from jsonschema import Draft202012Validator

from rumbo_common.bus import Consumidor, PublicadorMemoria
from rumbo_common.errores import ErrorDominio, problema
from rumbo_common.eventos import Evento

CONTRATOS = pathlib.Path(__file__).resolve().parents[3] / "contracts" / "eventos"


def _evento(**data):
    return Evento(type="UsuarioRegistrado", producer="identidad", correlation_id=uuid.uuid4(),
                  data=data or {"usuario_id": str(uuid.uuid4()), "rol": "emprendedor", "nombre": "Ana"})


def test_evento_cumple_contrato_json_schema():
    ev = _evento()
    esquema = json.loads((CONTRATOS / "UsuarioRegistrado.schema.json").read_text(encoding="utf-8"))
    errores = list(Draft202012Validator(esquema).iter_errors(json.loads(ev.model_dump_json())))
    assert errores == []


def test_evento_rechaza_datos_personales():  # RNF-09
    with pytest.raises(ValueError, match="email"):
        _evento(usuario_id=str(uuid.uuid4()), detalle={"email": "x@y.pe"})


def test_ida_y_vuelta_redis():
    ev = _evento()
    assert Evento.desde_redis({b"evento": ev.a_redis()["evento"].encode()}) == ev
    assert ev.stream == "rumbo.identidad"


def test_problema_rfc9457_sin_trazas():
    cuerpo = problema(ErrorDominio(422, "VAL-422", "Datos inválidos", "Revisa", [{"campo": "email", "mensaje": "x"}]), "cid")
    assert cuerpo["status"] == 422 and cuerpo["correlation_id"] == "cid" and "traceback" not in json.dumps(cuerpo)


class RedisFalso:
    def __init__(self):
        self.streams, self.acks, self.grupos = {}, [], set()

    def xgroup_create(self, s, g, id="0", mkstream=True):
        if (s, g) in self.grupos:
            raise Exception("BUSYGROUP Consumer Group name already exists")
        self.grupos.add((s, g))

    def xadd(self, s, campos, maxlen=None, approximate=True):
        self.streams.setdefault(s, []).append((f"{len(self.streams.get(s, []))}-0", campos))

    def xreadgroup(self, g, n, streams, count=50, block=None):
        if list(streams.values())[0] == "0":
            return []
        out = [(s, self.streams.pop(s, [])) for s in streams]
        return [x for x in out if x[1]]

    def xack(self, s, g, mid):
        self.acks.append((s, mid))

    def xpending_range(self, s, g, min, max, count):
        return [{"times_delivered": 5}]


def test_consumidor_procesa_confirma_y_es_idempotente_con_grupo_existente():
    r = RedisFalso()
    vistos = []
    Consumidor(r, "telemetria", "w1", ["rumbo.identidad"], vistos.append)
    c = Consumidor(r, "telemetria", "w1", ["rumbo.identidad"], vistos.append)  # BUSYGROUP no rompe
    ev = _evento()
    r.xadd("rumbo.identidad", ev.a_redis())
    assert c.un_ciclo() == 1
    assert vistos == [ev] and r.acks == [("rumbo.identidad", "0-0")]


def test_evento_que_falla_5_veces_va_a_dlq():
    r = RedisFalso()

    def falla(_):
        raise RuntimeError("bd caída")

    c = Consumidor(r, "telemetria", "w1", ["rumbo.identidad"], falla)
    r.xadd("rumbo.identidad", _evento().a_redis())
    c.un_ciclo()
    assert "rumbo.dlq" in r.streams and r.acks  # se movió a la DLQ y se confirmó


def test_publicador_memoria():
    p = PublicadorMemoria()
    p.publicar(_evento())
    assert len(p.eventos) == 1


def test_iniciar_en_hilo_crea_el_consumidor_dentro_del_hilo_daemon():
    import threading

    from rumbo_common.bus import iniciar_en_hilo

    arrancado, nunca = threading.Event(), threading.Event()

    class Falso:
        def ejecutar(self):
            arrancado.set()
            nunca.wait()

    hilo = iniciar_en_hilo(lambda: Falso(), "prueba")
    assert arrancado.wait(2) and hilo.daemon and hilo.name == "prueba"
