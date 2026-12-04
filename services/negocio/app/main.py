from fastapi import FastAPI

from app.api.negocio import router
from app.api.seguimiento import router as router_seguimiento
from app.core.config import config
from rumbo_common import fastapi_ext, logs

logs.configurar("svc-negocio", config().log_level)
app = FastAPI(title="Rumbo · svc-negocio", version="0.1.0", root_path="/api/v1")
fastapi_ext.instalar(app)
app.include_router(router)
app.include_router(router_seguimiento)


@app.get("/health", include_in_schema=False)
def health():
    return {"estado": "ok", "servicio": "negocio"}
