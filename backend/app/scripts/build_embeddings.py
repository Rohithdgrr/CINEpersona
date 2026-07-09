import asyncio
import json

from qdrant_client.models import PointStruct

from app.db.database import AsyncSessionLocal
from app.tools.corpus_tool import get_all_movies
from app.rag.embeddings import embed_batch
from app.rag.retriever import ensure_collection, upsert_movie_embeddings, get_collection_count


BATCH_SIZE = 100


async def build_embeddings():
    print("Building movie embeddings for CinePersona...")

    ensure_collection()
    print("Qdrant collection ready.")

    async with AsyncSessionLocal() as db:
        movies = await get_all_movies(db)

    print(f"Loaded {len(movies)} movies from local corpus.")

    if not movies:
        print("No movies found. Run fetch_corpus.py first.")
        return

    texts = []
    for m in movies:
        genres_str = " ".join(m.get("genres", []))
        text = f"title: {m['title']} overview: {m['overview']} genres: {genres_str}"
        texts.append(text)

    print(f"Computing embeddings for {len(texts)} movies...")

    all_points = []
    for i in range(0, len(texts), BATCH_SIZE):
        batch_texts = texts[i : i + BATCH_SIZE]
        batch_movies = movies[i : i + BATCH_SIZE]
        embeddings = embed_batch(batch_texts)

        points = []
        for j, movie in enumerate(batch_movies):
            embedding = embeddings[j].tolist()
            points.append(
                PointStruct(
                    id=movie["id"],
                    vector=embedding,
                    payload={
                        "title": movie["title"],
                        "overview": movie["overview"][:500] if movie["overview"] else "",
                        "genres": json.dumps(movie.get("genres", [])),
                        "vote_average": movie["vote_average"],
                    },
                )
            )
        all_points.extend(points)

        print(f"  Batch {i // BATCH_SIZE + 1}/{(len(texts) - 1) // BATCH_SIZE + 1} "
              f"({len(points)} movies)")

    print(f"Upserting {len(all_points)} vectors to Qdrant...")
    upsert_movie_embeddings(all_points)

    count = get_collection_count()
    print(f"\nDone! Qdrant collection has {count} movie vectors.")


if __name__ == "__main__":
    asyncio.run(build_embeddings())
