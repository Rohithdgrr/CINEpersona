from app.services.tmdb import tmdb


async def get_movie_details(movie_id: int) -> dict | None:
    try:
        data = await tmdb._get(f"/movie/{movie_id}")
        if not data.get("id"):
            return None
        return {
            "id": data["id"],
            "title": data.get("title"),
            "overview": data.get("overview", ""),
            "poster_path": data.get("poster_path"),
            "release_date": data.get("release_date", ""),
            "vote_average": data.get("vote_average", 0),
            "vote_count": data.get("vote_count", 0),
            "popularity": data.get("popularity", 0),
            "original_title": data.get("original_title"),
            "original_language": data.get("original_language"),
            "backdrop_path": data.get("backdrop_path"),
            "runtime": data.get("runtime"),
            "genres": [g["name"] for g in data.get("genres", [])],
        }
    except Exception:
        return None
