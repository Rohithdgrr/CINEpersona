import json
from app.db import repositories
from sqlalchemy.ext.asyncio import AsyncSession


async def load_persona(db: AsyncSession, user_id: str) -> dict:
    persona = await repositories.get_persona(db, user_id)
    if not persona:
        persona = {
            "name": "New Explorer",
            "description": "Getting to know your preferences.",
            "favorite_moods": [],
            "favorite_themes": [],
            "preferred_pace": "medium",
            "darkness_tolerance": 5,
            "complexity_preference": 5,
            "genre_affinities": {},
        }
        await repositories.save_persona(db, user_id, persona)
    return persona


async def update_persona_from_feedback(
    db: AsyncSession,
    user_id: str,
    movie: dict,
    action: str,
):
    persona = await load_persona(db, user_id)

    genres = movie.get("genres", [])
    overview = movie.get("overview", "").lower()
    title = movie.get("title", "").lower()

    themes = _extract_themes(overview, title)

    if action == "like":
        for theme in themes:
            if theme not in persona.get("favorite_themes", []):
                persona.setdefault("favorite_themes", []).append(theme)
        for genre in genres:
            affinities = persona.setdefault("genre_affinities", {})
            affinities[genre] = min(affinities.get(genre, 5) + 2, 10)
        persona["complexity_preference"] = min(
            persona.get("complexity_preference", 5) + 1, 10
        )

    elif action == "dislike":
        for genre in genres:
            affinities = persona.setdefault("genre_affinities", {})
            affinities[genre] = max(affinities.get(genre, 5) - 3, 0)
        if "darkness_tolerance" in persona:
            if any(w in overview for w in ["dark", "violent", "scary", "horror"]):
                persona["darkness_tolerance"] = max(persona["darkness_tolerance"] - 1, 1)

    elif action == "watched":
        for genre in genres:
            affinities = persona.setdefault("genre_affinities", {})
            affinities[genre] = min(affinities.get(genre, 5) + 1, 10)

    await repositories.save_persona(db, user_id, persona)


def _extract_themes(text: str, title: str = "") -> list[str]:
    theme_map = {
        "space": ["space", "alien", "planet", "galaxy", "cosmic", "universe"],
        "time": ["time", "temporal", "clock", "timeline", "time travel"],
        "human_connection": [
            "love", "relationship", "family", "friend", "connection", "together",
        ],
        "survival": ["survive", "survival", "fight for", "escape", "apocalypse"],
        "identity": ["identity", "who am i", "discover", "self", "transformation"],
        "technology": [
            "technology", "artificial", "robot", "ai", "computer", "digital",
        ],
        "adventure": [
            "adventure", "journey", "quest", "explore", "expedition", "discover",
        ],
        "mystery": ["mystery", "secret", "puzzle", "investigate", "uncover"],
        "war": ["war", "battle", "soldier", "military", "conflict"],
        "fantasy": ["magic", "mythical", "dragon", "spell", "enchanted", "fantasy"],
    }
    found = []
    for theme, keywords in theme_map.items():
        if any(kw in text for kw in keywords):
            found.append(theme)
        if any(kw in title for kw in keywords):
            if theme not in found:
                found.append(theme)
    return found[:5]
