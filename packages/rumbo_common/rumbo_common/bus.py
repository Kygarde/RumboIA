"""Bus de eventos sobre Redis Streams (ADR-018).

- Publicar: XADD con MAXLEN aproximado para no exceder 256 MB del plan gratuito.
- Consumir: XREADGROUP con BLOCK de 30 s (cuida la cuota de comandos) y XACK solo tras procesar.
- Idempotencia: la hace el consumidor con su tabla eventos_procesados (ver `Consumidor.procesar`).
- Fallos: tras MAX_INTENTOS, el evento va al stream rumbo.dlq.
"""
from __future__ import annotations

import logging
import threading
import time
from typing import Callable, Protocol

from .eventos import STREAM_DLQ, Evento

log = logging.getLogger("rumbo.bus")

MAXLEN = 10_000
BLOCK_MS = 30_000
MAX_INTENTOS = 5


class Publicador(Protocol):
    def publicar(self, evento: Evento) -> None: ...


class PublicadorRedis:
    def __init__(self, redis_cliente, reintentos: int = 3) -> None:
        self._r = redis_cliente
        self._reintentos = reintentos

    def publicar(self, evento: Evento) -> None:
        espera = 0.2
        for intento in range(1, self._reintentos + 1):
            try:
                self._r.xadd(evento.stream, evento.a_redis(), maxlen=MAXLEN, approximate=True)
                return
            except Exception:  # noqa: BLE001 - se registra y se reintenta
                log.warning("publicacion_fallida", extra={"evento": evento.type, "intento": intento})
                if intento == self._reintentos:
                    log.error("evento_no_publicado", extra={"evento": evento.type, "event_id": str(evento.event_id)})
                    return  # no se rompe la operación del usuario: el dato ya está en BD
                time.sleep(espera)
                espera *= 2


class PublicadorMemoria:
    """Para pruebas: guarda lo publicado en una lista."""

    def __init__(self) -> None:
        self.eventos: list[Evento] = []

    def publicar(self, evento: Evento) -> None:
        self.eventos.append(evento)


class Consumidor:
    """Bucle de consumo de un grupo sobre varios streams."""

    def __init__(self, redis_cliente, grupo: str, nombre: str, streams: list[str],
                 manejador: Callable[[Evento], None]) -> None:
        self._r = redis_cliente
        self._grupo = grupo
        self._nombre = nombre
        self._streams = streams
        self._manejador = manejador
        for s in streams:
            try:
                self._r.xgroup_create(s, grupo, id="0", mkstream=True)
            except Exception as e:  # BUSYGROUP: el grupo ya existe
                if "BUSYGROUP" not in str(e):
                    raise

    def procesar(self, stream: str, msg_id: str, campos: dict) -> None:
        try:
            evento = Evento.desde_redis(campos)
            self._manejador(evento)
            self._r.xack(stream, self._grupo, msg_id)
        except Exception:  # noqa: BLE001
            entregas = self._entregas(stream, msg_id)
            log.exception("evento_fallido", extra={"stream": stream, "msg_id": msg_id, "entregas": entregas})
            if entregas >= MAX_INTENTOS:
                self._r.xadd(STREAM_DLQ, {**_texto(campos), "origen": stream, "grupo": self._grupo}, maxlen=MAXLEN, approximate=True)
                self._r.xack(stream, self._grupo, msg_id)

    def _entregas(self, stream: str, msg_id: str) -> int:
        try:
            info = self._r.xpending_range(stream, self._grupo, min=msg_id, max=msg_id, count=1)
            return int(info[0]["times_delivered"]) if info else 1
        except Exception:  # noqa: BLE001
            return 1

    def un_ciclo(self) -> int:
        # Primero los pendientes propios (reintentos); luego los nuevos.
        procesados = 0
        for id_lectura in ("0", ">"):
            respuesta = self._r.xreadgroup(self._grupo, self._nombre, {s: id_lectura for s in self._streams},
                                           count=50, block=None if id_lectura == "0" else BLOCK_MS)
            for stream, mensajes in respuesta or []:
                stream = stream.decode() if isinstance(stream, bytes) else stream
                for msg_id, campos in mensajes:
                    if not campos:
                        continue
                    self.procesar(stream, msg_id, campos)
                    procesados += 1
        return procesados

    def ejecutar(self) -> None:  # pragma: no cover - bucle infinito
        log.info("consumidor_iniciado", extra={"grupo": self._grupo, "streams": self._streams})
        while True:
            try:
                self.un_ciclo()
            except Exception:  # noqa: BLE001
                log.exception("ciclo_fallido")
                time.sleep(5)


def redis_consumidor(url: str):
    """Conexión para XREADGROUP con BLOCK: el tiempo de lectura del socket debe superar al BLOCK, si no redis-py
    corta cada espera con TimeoutError (visto en Upstash, Iteración 6). Keepalive y health check reviven
    la conexión si el proveedor la cierra por inactividad."""
    import redis
    return redis.Redis.from_url(url, socket_timeout=BLOCK_MS / 1000 + 15, socket_connect_timeout=10,
                                socket_keepalive=True, health_check_interval=25)


def iniciar_en_hilo(crear: Callable[[], Consumidor], nombre: str) -> threading.Thread:
    """ADR-025: en Render Free no hay background workers gratis. El consumidor corre en un hilo daemon del
    mismo proceso web. Si Render duerme el servicio, el grupo de Redis guarda la posición y al despertar se
    procesa lo pendiente. `crear` se llama dentro del hilo: un Redis caído no bloquea el arranque de la API."""
    def correr() -> None:  # pragma: no cover - bucle infinito
        while True:
            try:
                crear().ejecutar()
            except Exception:  # noqa: BLE001
                log.exception("consumidor_en_hilo_caido", extra={"hilo": nombre})
                time.sleep(10)

    hilo = threading.Thread(target=correr, name=nombre, daemon=True)
    hilo.start()
    return hilo


def _texto(campos: dict) -> dict[str, str]:
    return {(k.decode() if isinstance(k, bytes) else k): (v.decode() if isinstance(v, bytes) else v) for k, v in campos.items()}
