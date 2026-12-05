from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.anuncios import router as router_anuncios
from app.api.marketplace import router
from app.core.config import config
from rumbo_common import fastapi_ext, logs
from rumbo_common.bus import iniciar_en_hilo

logs.configurar("svc-marketplace", config().log_level)


@asynccontextmanager
async def ciclo(_app: FastAPI):
    if config().consumidor_en_proceso:   # ADR-025: en Render el consumidor de eventos vive en la API
        from app.consumidor import crear
        iniciar_en_hilo(crear, "consumidor-marketplace")
    yield


app = FastAPI(title="Rumbo · svc-marketplace", version="0.1.0", root_path="/api/v1", lifespan=ciclo)
fastapi_ext.instalar(app)
app.include_router(router)
app.include_router(router_anuncios)


@app.get("/health", include_in_schema=False)
def health():
    return {"estado": "ok", "servicio": "marketplace"}
