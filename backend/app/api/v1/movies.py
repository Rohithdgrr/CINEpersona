from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.schemas.movie import MovieDetail, MovieSearchResult, MovieOut
from app.services.tmdb import tmdb
from app.tools.corpus_tool import get_movie_by_id, search_movies, get_movies_by_ids
from app.tools.tmdb_tool import get_movie_details as tmdb_details
from app.rag.embeddings import embed_text
from app.rag.retriever import search_by_vector

router = APIRouter(tags=["Movies"])


@router.get("/popular", response_model=list[MovieSearchResult])
async def popular(page: int = Query(default=1, ge=1, le=10)):
    data = await tmdb.popular(page=page)
    results = data.get("results", [])
    return [
        MovieSearchResult(
            id=m["id"],
            title=m["title"],
            overview=m.get("overview", ""),
            poster_path=m.get("poster_path"),
            release_date=m.get("release_date", ""),
            vote_average=m.get("vote_average", 0),
        )
        for m in results
    ]


@router.get("/search", response_model=list[MovieSearchResult])
async def search(
    q: str = Query(min_length=1),
    limit: int = Query(default=20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    results = await search_movies(db, q, limit)
    return [MovieSearchResult(**m) for m in results]


@router.get("/{movie_id}", response_model=MovieDetail)
async def movie_detail(movie_id: int, db: AsyncSession = Depends(get_db)):
    movie = await get_movie_by_id(db, movie_id)
    if movie:
        return MovieDetail(**movie)
    details = await tmdb_details(movie_id)
    if details:
        return MovieDetail(**details)
    raise HTTPException(status_code=404, detail="Movie not found")


@router.get("/{movie_id}/similar", response_model=list[MovieSearchResult])
async def similar(
    movie_id: int,
    limit: int = Query(default=10, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
):
    movie = await get_movie_by_id(db, movie_id)
    if not movie:
        return []

    text = f"{movie['title']} {movie['overview']} {' '.join(movie['genres'])}"
    query_vec = embed_text(text)
    results = search_by_vector(query_vec, top_k=limit + 1)

    similar_ids = [mid for mid, _ in results if mid != movie_id][:limit]
    movies = await get_movies_by_ids(db, similar_ids)
    return [MovieSearchResult(**m) for m in movies]
