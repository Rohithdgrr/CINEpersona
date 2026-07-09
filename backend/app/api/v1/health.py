import logging

from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy import select, func

from app.db.database import AsyncSessionLocal
from app.db.models import Movie
from app.rag.retriever import get_collection_count

logger = logging.getLogger(__name__)

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    status: str
    service: str = "CinePersona"
    database: str
    movies_in_db: int = 0
    qdrant_vectors: int = 0


@router.get("/health", response_model=HealthResponse)
async def health():
    db_ok = False
    qdrant_count = 0
    movie_count = 0
    try:
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(func.count(Movie.id)))
            movie_count = result.scalar() or 0
            db_ok = True
    except Exception as e:
        logger.warning("Health check DB failed: %s", e)

    try:
        qdrant_count = get_collection_count()
    except Exception as e:
        logger.warning("Health check Qdrant failed: %s", e)

    overall = "ok" if db_ok else "degraded"

    return HealthResponse(
        status=overall,
        database="ok" if db_ok else "error",
        movies_in_db=movie_count,
        qdrant_vectors=qdrant_count,
    )
