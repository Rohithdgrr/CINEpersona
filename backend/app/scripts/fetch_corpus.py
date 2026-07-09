import asyncio
import json

from sqlalchemy.dialects.sqlite import insert

from app.db.database import AsyncSessionLocal, engine
from app.db.models import Base, Movie
from app.services.tmdb import tmdb


TOTAL_PAGES = 250


async def create_database():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)


async def save_movies(movies: list[dict]):
    async with AsyncSessionLocal() as session:
        for movie in movies:
            if not movie.get("id"):
                continue

            statement = insert(Movie).values(
                id=movie["id"],
                title=movie.get("title", "Unknown"),
                original_title=movie.get("original_title"),
                overview=movie.get("overview"),
                original_language=movie.get("original_language"),
                release_date=movie.get("release_date"),
                poster_path=movie.get("poster_path"),
                backdrop_path=movie.get("backdrop_path"),
                genre_ids=json.dumps(movie.get("genre_ids", [])),
                popularity=movie.get("popularity", 0),
                vote_average=movie.get("vote_average", 0),
                vote_count=movie.get("vote_count", 0),
            )

            statement = statement.on_conflict_do_update(
                index_elements=["id"],
                set_={
                    "title": statement.excluded.title,
                    "overview": statement.excluded.overview,
                    "popularity": statement.excluded.popularity,
                    "vote_average": statement.excluded.vote_average,
                    "vote_count": statement.excluded.vote_count,
                    "backdrop_path": statement.excluded.backdrop_path,
                },
            )

            await session.execute(statement)

        await session.commit()


async def fetch_corpus():
    print("Starting TMDB corpus ingestion...")

    await create_database()

    total_movies = 0

    for page in range(1, TOTAL_PAGES + 1):
        try:
            data = await tmdb.discover(page)

            movies = data.get("results", [])

            await save_movies(movies)

            total_movies += len(movies)

            print(
                f"Page {page}/{TOTAL_PAGES} | "
                f"Fetched: {len(movies)} | "
                f"Processed: {total_movies}"
            )

            await asyncio.sleep(0.1)

        except Exception as error:
            print(f"Page {page} failed: {error}")
            await asyncio.sleep(2)

    print("\nCorpus ingestion complete.")
    print(f"Processed {total_movies} movie records.")


if __name__ == "__main__":
    asyncio.run(fetch_corpus())