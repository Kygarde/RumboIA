"""API Gateway: única puerta de entrada (06_ARQUITECTURA.md §1)."""
from __future__ import annotations

import asyncio
import time
import uuid
from contextlib import asynccontextmanager

import httpx
import redis
from fastapi import FastAPI, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app import rutas
from app.config import config
from app.limite import LimitadorVentana
from rumbo_common import logs
from rumbo_common.bus import PublicadorRedis
from rumbo_common.errores import ErrorDominio, problema
from rumbo_common.eventos import Evento
from rumbo_common.seguridad import COOKIE, verificar

cfg = config()
logs.configurar("api-gateway", cfg.log_level)
limitador = LimitadorVentana(cfg.rate_limit_por_minuto, 60)
# Límites propios (en memoria: se reinician si Render duerme el gateway; acotan ráfagas, no son contabilidad)
limitadores_especiales = {"registro": LimitadorVentana(cfg.limite_registros_por_hora, 3600),
                          "analisis": LimitadorVentana(cfg.limite_analisis_por_dia, 86400)}
MENSAJES_LIMITE = {"registro": ("GW-REGISTROS", "Se crearon demasiadas cuentas desde tu conexión. Intenta de nuevo en {s} s."),
                   "analisis": ("GW-ANALISIS", "Llegaste al límite diario de análisis con IA. Intenta de nuevo en {s} s.")}
SERVICIOS_DESPERTAR = ("identidad", "negocio", "inteligencia", "marketplace", "telemetria")
publicador = PublicadorRedis(redis.Redis.from_url(cfg.redis_url), reintentos=1)
# accept-encoding no se reenvía: httpx pide solo lo que sabe descomprimir. En Render, el borde pedía br/zstd al
# servicio, httpx no lo descomprimía y el gateway entregaba bytes comprimidos como JSON (Iteración 6).
CABECERAS_SALTO = {"host", "content-length", "connection", "keep-alive", "transfer-encoding", "upgrade", "content-encoding",
                   "accept-encoding"}


@asynccontextmanager
async def ciclo(app: FastAPI):
    app.state.http = httpx.AsyncClient(timeout=httpx.Timeout(5.0, read=90.0))  # 5 s; 90 s para rutas de IA
    yield
    await app.state.http.aclose()


app = FastAPI(title="Rumbo · API Gateway", version="0.1.0", lifespan=ciclo, docs_url="/docs")
app.add_middleware(CORSMiddleware, allow_origins=cfg.cors_origenes.split(","), allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"], expose_headers=["X-Correlation-Id"])


def _error(err: ErrorDominio, cid: str, extra: dict | None = None) -> JSONResponse:
    return JSONResponse(problema(err, cid), status_code=err.status, media_type="application/problem+json",
                        headers={"X-Correlation-Id": cid, **(extra or {})})


def _ip_cliente(request: Request) -> str:
    cabeceras = {k.lower(): v for k, v in request.headers.items()}
    return rutas.ip_cliente(cabeceras, request.client.host if request.client else None, cfg.rumbo_secreto_borde)


def _borde(request: Request) -> None:
    if not rutas.borde_valido(request.headers.get(rutas.CABECERA_BORDE), cfg.rumbo_secreto_borde):
        raise ErrorDominio(403, "GW-BORDE", "Acceso no permitido", "Usa Rumbo desde su página web.")


@app.get("/health")
def health():
    return {"estado": "ok", "servicio": "gateway"}


@app.get(rutas.PREFIJO + "/sistema/despertar")
async def despertar(request: Request) -> JSONResponse:
    """La pantalla de login lo llama al abrirse: despierta a la vez los 5 servicios (Render Free los duerme tras
    15 min). Público, pero exige el secreto del borde y cuenta para el límite por IP."""
    cid = str(uuid.uuid4())
    try:
        _borde(request)
        ok, espera = limitador.permitir(_ip_cliente(request))
        if not ok:
            raise ErrorDominio(429, "GW-429", "Demasiadas solicitudes", f"Intenta de nuevo en {espera} s.")
    except ErrorDominio as e:
        return _error(e, cid)
    cab = {rutas.CABECERA_BORDE: cfg.rumbo_secreto_borde} if cfg.rumbo_secreto_borde else {}

    async def salud(svc: str) -> tuple[str, bool]:
        try:
            r = await request.app.state.http.get(cfg.url(svc) + "/health", headers=cab)
            return svc, r.status_code == 200
        except httpx.HTTPError:
            return svc, False

    estados = dict(await asyncio.gather(*(salud(s) for s in SERVICIOS_DESPERTAR)))
    return JSONResponse({"listo": all(estados.values()), "servicios": estados}, headers={"X-Correlation-Id": cid})


@app.api_route(rutas.PREFIJO + "/{ruta:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy(ruta: str, request: Request) -> Response:
    inicio = time.perf_counter()
    cid = request.headers.get("X-Correlation-Id") or str(uuid.uuid4())
    ruta = "/" + ruta
    metodo = request.method
    servicio = rutas.resolver(ruta)
    usuario_id = None
    status = 500
    try:
        _borde(request)
        if not servicio:
            raise ErrorDominio(404, "GW-404", "Ruta no encontrada", "La ruta solicitada no existe.")
        if not rutas.csrf_valido(metodo, {k.lower(): v for k, v in request.headers.items()}):
            raise ErrorDominio(403, "GW-CSRF", "Solicitud rechazada", "Falta la cabecera X-Requested-With.")
        if not rutas.es_publica(metodo, ruta):
            ident = verificar(request.cookies.get(COOKIE), cfg.clave_publica)  # 401 si falta o expiró
            usuario_id = ident.usuario_id
        ip = _ip_cliente(request)
        clave = str(usuario_id) if usuario_id else ip
        ok, espera = limitador.permitir(clave)
        if not ok:
            raise ErrorDominio(429, "GW-429", "Demasiadas solicitudes", f"Intenta de nuevo en {espera} s.")
        especial = rutas.limite_especial(metodo, ruta)
        clave_especial = ip if especial == "registro" else clave
        if especial:
            lleno, espera = limitadores_especiales[especial].lleno(clave_especial)
            if lleno:
                codigo, texto = MENSAJES_LIMITE[especial]
                raise ErrorDominio(429, codigo, "Límite alcanzado", texto.format(s=espera))

        cabeceras = {k: v for k, v in request.headers.items()
                     if k.lower() not in CABECERAS_SALTO | {rutas.CABECERA_BORDE, rutas.CABECERA_IP}}
        cabeceras["X-Correlation-Id"] = cid
        cabeceras["X-Forwarded-For"] = ip
        if cfg.rumbo_secreto_borde:
            cabeceras[rutas.CABECERA_BORDE] = cfg.rumbo_secreto_borde
        try:
            r = await request.app.state.http.request(metodo, cfg.url(servicio) + ruta, params=request.query_params,
                                                     content=await request.body(), headers=cabeceras)
        except httpx.TimeoutException as e:
            raise ErrorDominio(504, "GW-504", "Tiempo de espera agotado", "El servicio tardó demasiado. Intenta de nuevo.") from e
        except httpx.HTTPError as e:
            # Servicio caído o despertando (cold start, RNF-04): el frontend reintenta
            raise ErrorDominio(503, "GW-503", "Servicio no disponible", "Estamos despertando el servicio. Intenta en unos segundos.") from e
        status = r.status_code
        if especial and r.status_code in (201, 202):   # solo cuenta lo que se creó de verdad
            limitadores_especiales[especial].anotar(clave_especial)
        salida = Response(content=r.content, status_code=r.status_code, media_type=r.headers.get("content-type"))
        for k, v in r.headers.multi_items():
            if k.lower() not in CABECERAS_SALTO | {"content-type"}:
                salida.headers.append(k, v)  # incluye Set-Cookie del login/logout
        salida.headers["X-Correlation-Id"] = cid
        return salida
    except ErrorDominio as e:
        status = e.status
        return _error(e, cid, {"Retry-After": e.detalle.split()[-2]} if e.status == 429 else None)
    finally:
        duracion = int((time.perf_counter() - inicio) * 1000)
        try:
            ev = Evento(type="RequestCompletado", producer="gateway", correlation_id=uuid.UUID(cid),
                        user_id=usuario_id,
                        data={"servicio": servicio or "desconocido", "metodo": metodo, "ruta_plantilla": rutas.plantilla(ruta),
                              "status": status, "duracion_ms": duracion, "es_ruta_ia": rutas.es_ruta_ia(ruta)})
            await run_in_threadpool(publicador.publicar, ev)
        except ValueError:
            pass  # correlation-id inválido enviado por el cliente: no se mide
