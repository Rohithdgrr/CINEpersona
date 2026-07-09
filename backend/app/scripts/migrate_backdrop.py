import asyncio
from sqlalchemy import text
from app.db.database import engine, AsyncSessionLocal
from app.tools.tmdb_tool import get_movie_details


async def migrate():
    async with engine.begin() as conn:
        try:
            await conn.execute(text("ALTER TABLE movies ADD COLUMN backdrop_path VARCHAR(500)"))
            print("Added backdrop_path column")
        except Exception:
            print("Column backdrop_path already exists")

    async with AsyncSessionLocal() as db:
        result = await db.execute(text("SELECT id FROM movies WHERE backdrop_path IS NULL LIMIT 500"))
        rows = result.fetchall()
        ids = [r[0] for r in rows]

        if not ids:
            print("All movies already have backdrop_path")
            return

        print(f"Backfilling backdrop_path for {len(ids)} movies...")
        for mid in ids:
            try:
                details = await get_movie_details(mid)
                bp = details.get("backdrop_path") if details else None
                if bp:
                    await db.execute(
                        text("UPDATE movies SET backdrop_path = :bp WHERE id = :id"),
                        {"bp": bp, "id": mid},
                    )
            except Exception as e:
                print(f"  Skip {mid}: {e}")
        await db.commit()
        print("Backfill complete")


if __name__ == "__main__":
    asyncio.run(migrate())
