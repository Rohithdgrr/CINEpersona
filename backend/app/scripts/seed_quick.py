import asyncio, json
from app.db.database import AsyncSessionLocal, engine
from app.db.models import Base, Movie
from app.services.tmdb import tmdb
from sqlalchemy.dialects.sqlite import insert


async def seed():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    total = 0
    for page in range(1, 11):
        data = await tmdb.discover(page)
        movies = data.get("results", [])
        async with AsyncSessionLocal() as session:
            for m in movies:
                if not m.get("id"):
                    continue
                stmt = insert(Movie).values(
                    id=m["id"],
                    title=m.get("title", "Unknown"),
                    original_title=m.get("original_title"),
                    overview=m.get("overview"),
                    original_language=m.get("original_language"),
                    release_date=m.get("release_date"),
                    poster_path=m.get("poster_path"),
                    backdrop_path=m.get("backdrop_path"),
                    genre_ids=json.dumps(m.get("genre_ids", [])),
                    popularity=m.get("popularity", 0),
                    vote_average=m.get("vote_average", 0),
                    vote_count=m.get("vote_count", 0),
                )
                stmt = stmt.on_conflict_do_update(
                    index_elements=["id"],
                    set_={
                        "title": stmt.excluded.title,
                        "overview": stmt.excluded.overview,
                        "popularity": stmt.excluded.popularity,
                        "vote_average": stmt.excluded.vote_average,
                        "vote_count": stmt.excluded.vote_count,
                        "backdrop_path": stmt.excluded.backdrop_path,
                    },
                )
                await session.execute(stmt)
            await session.commit()
        total += len(movies)
        print(f"Page {page}: {len(movies)} movies (total: {total})")

    print(f"\nSeeded {total} movies into SQLite")

    from app.rag.retriever import ensure_collection, upsert_movie_embeddings, get_collection_count
    from app.rag.embeddings import embed_batch
    from qdrant_client.models import PointStruct

    ensure_collection()

    async with AsyncSessionLocal() as db:
        from app.tools.corpus_tool import get_all_movies
        all_movies = await get_all_movies(db)

    print(f"Building embeddings for {len(all_movies)} movies...")

    texts = []
    for m in all_movies:
        genres_str = " ".join(m.get("genres", []))
        text = f"title: {m['title']} overview: {m['overview']} genres: {genres_str}"
        texts.append(text)

    points = []
    for i in range(0, len(texts), 100):
        batch_texts = texts[i : i + 100]
        batch_movies = all_movies[i : i + 100]
        embeddings = embed_batch(batch_texts)
        for j, movie in enumerate(batch_movies):
            points.append(
                PointStruct(
                    id=movie["id"],
                    vector=embeddings[j].tolist(),
                    payload={
                        "title": movie["title"],
                        "overview": movie["overview"][:500] if movie["overview"] else "",
                        "genres": json.dumps(movie.get("genres", [])),
                        "vote_average": movie["vote_average"],
                    },
                )
            )
        print(f"  Embeddings batch {i // 100 + 1}/{(len(texts) - 1) // 100 + 1}")

    print(f"Upserting {len(points)} vectors to Qdrant...")
    upsert_movie_embeddings(points)

    count = get_collection_count()
    print(f"Done! Qdrant has {count} vectors")


if __name__ == "__main__":
    asyncio.run(seed())
