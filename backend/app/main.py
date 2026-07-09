import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.api.v1.router import api_router
from app.db.database import engine
from app.db.models import Base
from app.rag.retriever import ensure_collection

logger = logging.getLogger(__name__)

MISSING_KEYS: list[str] = []


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    ensure_collection()
    if not settings.tmdb_api_key:
        MISSING_KEYS.append("TMDB_API_KEY")
    if not settings.openrouter_api_key and not settings.nvidia_api_key:
        MISSING_KEYS.append("OPENROUTER_API_KEY or NVIDIA_API_KEY")
    if MISSING_KEYS:
        logger.warning("Missing API keys: %s", ", ".join(MISSING_KEYS))
    yield


app = FastAPI(
    title="CinePersona API",
    version="0.3.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled exception on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error. Please try again later."},
    )


app.include_router(api_router)


@app.get("/")
async def root():
    return {"name": "CinePersona", "docs": "/docs", "version": "0.3.0"}
