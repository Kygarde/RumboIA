from fastapi import FastAPI

from app.api.analisis import router
from app.api.planes import router as router_planes
from app.core.config import config
from rumbo_common import fastapi_ext, logs

logs.configurar("svc-inteligencia", config().log_level)
app = FastAPI(title="Rumbo · svc-inteligencia", version="0.1.0", root_path="/api/v1")
fastapi_ext.instalar(app)
app.include_router(router)
app.include_router(router_planes)


@app.get("/health", include_in_schema=False)
def health():
    return {"estado": "ok", "servicio": "inteligencia"}
