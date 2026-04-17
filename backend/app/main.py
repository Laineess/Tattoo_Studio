"""
app/main.py
Entrypoint FastAPI
"""
import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.core.config import settings
from app.api.router import api_router
from app.services.scheduler import scheduler_loop


# ── Rate limit global ──
limiter = Limiter(key_func=get_remote_address, default_limits=["300/hour"])


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Lanza tarea en background
    task = asyncio.create_task(scheduler_loop())
    print(f"🖤 {settings.app_name} — {settings.env} — http://localhost:8000")
    yield
    task.cancel()


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ── CORS ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Rutas API ──
app.include_router(api_router, prefix=settings.api_v1_prefix)


# ── Health check ──
@app.get("/api/health")
def health():
    return {"status": "ok", "env": settings.env, "version": "1.0.0"}


# ── Archivos subidos ──
uploads_path = Path(settings.upload_dir)
uploads_path.mkdir(exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(uploads_path)), name="uploads")


# ── Frontend estático ──
frontend_path = Path(__file__).resolve().parent.parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")

    @app.get("/")
    def serve_index():
        return FileResponse(frontend_path / "index.html")

    @app.get("/admin.html")
    def serve_admin():
        return FileResponse(frontend_path / "admin.html")

    @app.get("/{path:path}")
    def serve_static_fallback(path: str):
        f = frontend_path / path
        if f.exists() and f.is_file():
            return FileResponse(f)
        # SPA fallback
        return FileResponse(frontend_path / "index.html")


# ── Error handler genérico ──
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    if settings.debug:
        return JSONResponse(status_code=500, content={"detail": str(exc)})
    return JSONResponse(status_code=500, content={"detail": "Error interno del servidor"})
