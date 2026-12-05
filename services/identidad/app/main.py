from fastapi import FastAPI

from app.api.admin import router as router_admin
from app.api.auth import router
from app.core.config import config
from rumbo_common import fastapi_ext, logs

logs.configurar("svc-identidad", config().log_level)
app = FastAPI(title="Rumbo · svc-identidad", version="0.1.0", root_path="/api/v1")
fastapi_ext.instalar(app)
app.include_router(router)
app.include_router(router_admin)


@app.get("/health", include_in_schema=False)
def health():
    return {"estado": "ok", "servicio": "identidad"}
