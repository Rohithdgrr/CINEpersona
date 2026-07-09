import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Movie


GENRE_MAP = {
    28: "Action", 12: "Adventure", 16: "Animation", 35: "Comedy",
    80: "Crime", 99: "Documentary", 18: "Drama", 10751: "Family",
    14: "Fantasy", 36: "History", 27: "Horror", 10402: "Music",
    9648: "Mystery", 10749: "Romance", 878: "Science Fiction",
    10770: "TV Movie", 53: "Thriller", 10752: "War", 37: "Western",
}


async def get_movie_by_id(db: AsyncSession, movie_id: int) -> dict | None:
    result = await db.execute(select(Movie).where(Movie.id == movie_id))
    movie = result.scalar_one_or_none()
    if not movie:
        return None
    return _movie_to_dict(movie)


async def search_movies(
    db: AsyncSession, query: str, limit: int = 20
) -> list[dict]:
    stmt = (
        select(Movie)
        .where(Movie.title.ilike(f"%{query}%"))
        .order_by(Movie.popularity.desc())
        .limit(limit)
    )
    result = await db.execute(stmt)
    return [_movie_to_dict(m) for m in result.scalars().all()]


async def get_movies_by_ids(
    db: AsyncSession, movie_ids: list[int]
) -> list[dict]:
    if not movie_ids:
        return []
    result = await db.execute(
        select(Movie).where(Movie.id.in_(movie_ids))
    )
    movies = result.scalars().all()
    id_order = {mid: i for i, mid in enumerate(movie_ids)}
    movies.sort(key=lambda m: id_order.get(m.id, 999))
    return [_movie_to_dict(m) for m in movies]


async def get_all_movies(db: AsyncSession) -> list[dict]:
    result = await db.execute(
        select(Movie).order_by(Movie.popularity.desc())
    )
    return [_movie_to_dict(m) for m in result.scalars().all()]


async def get_movie_count(db: AsyncSession) -> int:
    from sqlalchemy import func
    result = await db.execute(select(func.count(Movie.id)))
    return result.scalar() or 0


def _parse_genres(genre_ids_str: str | None) -> list[str]:
    if not genre_ids_str:
        return []
    try:
        ids = json.loads(genre_ids_str)
        return [GENRE_MAP.get(gid, "Unknown") for gid in ids]
    except (json.JSONDecodeError, TypeError):
        return []


def _movie_to_dict(movie: Movie) -> dict:
    genres = _parse_genres(movie.genre_ids)
    return {
        "id": movie.id,
        "title": movie.title,
        "overview": movie.overview or "",
        "poster_path": movie.poster_path,
        "backdrop_path": movie.backdrop_path,
        "release_date": movie.release_date or "",
        "vote_average": movie.vote_average,
        "vote_count": movie.vote_count,
        "popularity": movie.popularity,
        "original_title": movie.original_title,
        "original_language": movie.original_language,
        "genres": genres,
        "genre_ids_raw": movie.genre_ids or "[]",
    }
