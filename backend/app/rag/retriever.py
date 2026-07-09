import logging
import numpy as np
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

from app.core.config import settings

logger = logging.getLogger(__name__)

COLLECTION_NAME = "movies"
VECTOR_SIZE = 384

_client: QdrantClient | None = None


def get_qdrant() -> QdrantClient:
    global _client
    if _client is None:
        _client = QdrantClient(path=settings.qdrant_path)
    return _client


def ensure_collection():
    try:
        client = get_qdrant()
        collections = client.get_collections().collections
        names = [c.name for c in collections]
        if COLLECTION_NAME not in names:
            client.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
            )
    except Exception as e:
        logger.error("Failed to ensure Qdrant collection: %s", e)


def upsert_movie_embeddings(points: list[PointStruct]):
    try:
        client = get_qdrant()
        client.upsert(collection_name=COLLECTION_NAME, points=points)
    except Exception as e:
        logger.error("Qdrant upsert failed: %s", e)


def search_by_vector(
    query_vector: np.ndarray,
    top_k: int = 50,
    score_threshold: float | None = None,
) -> list[tuple[int, float]]:
    try:
        client = get_qdrant()
        kwargs = {
            "collection_name": COLLECTION_NAME,
            "query": query_vector.tolist(),
            "limit": top_k,
        }
        if score_threshold is not None:
            kwargs["score_threshold"] = score_threshold
        result = client.query_points(**kwargs)
        return [(hit.id, hit.score) for hit in result.points]
    except Exception as e:
        logger.error("Qdrant search failed: %s", e)
        return []


def get_collection_count() -> int:
    try:
        client = get_qdrant()
        info = client.get_collection(collection_name=COLLECTION_NAME)
        return info.points_count
    except Exception as e:
        logger.error("Qdrant collection count failed: %s", e)
        return 0


def delete_collection():
    try:
        client = get_qdrant()
        if COLLECTION_NAME in [c.name for c in client.get_collections().collections]:
            client.delete_collection(COLLECTION_NAME)
    except Exception as e:
        logger.error("Qdrant delete collection failed: %s", e)
