from fastapi import FastAPI

from app.api.anuncios import router as router_anuncios
from app.api.marketplace import router
from app.core.config import config
from rumbo_common import fastapi_ext, logs

logs.configurar("svc-marketplace", config().log_level)
app = FastAPI(title="Rumbo · svc-marketplace", version="0.1.0", root_path="/api/v1")
fastapi_ext.instalar(app)
app.include_router(router)
app.include_router(router_anuncios)


@app.get("/health", include_in_schema=False)
def health():
    return {"estado": "ok", "servicio": "marketplace"}
