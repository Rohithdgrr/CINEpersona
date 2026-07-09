import logging
import httpx
from app.core.config import settings

logger = logging.getLogger(__name__)


class TMDBService:
    def __init__(self):
        self.base_url = settings.tmdb_base_url
        self.params = {"api_key": settings.tmdb_api_key}
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(timeout=20.0)
        return self._client

    async def _get(self, path: str, **params):
        client = await self._get_client()
        try:
            response = await client.get(
                f"{self.base_url}{path}",
                params={**self.params, **params},
            )
            response.raise_for_status()
            return response.json()
        except httpx.TimeoutException:
            logger.warning("TMDB timeout on %s", path)
            return {"results": []}
        except httpx.HTTPStatusError as e:
            logger.warning("TMDB HTTP %d on %s", e.response.status_code, path)
            return {"results": []}
        except Exception as e:
            logger.warning("TMDB error on %s: %s", path, e)
            return {"results": []}

    async def popular(self, page: int = 1):
        return await self._get("/movie/popular", language="en-US", page=page)

    async def search(self, query: str, page: int = 1):
        return await self._get(
            "/search/movie",
            query=query,
            include_adult="false",
            language="en-US",
            page=page,
        )

    async def discover(self, page: int = 1):
        return await self._get(
            "/discover/movie",
            include_adult="false",
            language="en-US",
            sort_by="popularity.desc",
            page=page,
        )


tmdb = TMDBService()
