import json
import math
from difflib import SequenceMatcher


def calculate_semantic_score(semantic_similarity: float) -> float:
    return float(semantic_similarity)


def calculate_persona_score(
    movie: dict, persona: dict, positive_preferences: list[str]
) -> float:
    score = 0.0
    movie_text = (
        f"{movie.get('title', '')} {movie.get('overview', '')} "
        f"{' '.join(movie.get('genres', []))}"
    ).lower()

    favorite_themes = persona.get("favorite_themes", [])
    for theme in favorite_themes:
        if theme.lower() in movie_text:
            score += 0.15

    genre_affinities = persona.get("genre_affinities", {})
    for genre in movie.get("genres", []):
        affinity = genre_affinities.get(str(genre), 0)
        score += affinity / 100

    for pref in positive_preferences:
        if pref.lower() in movie_text:
            score += 0.1

    return min(score, 1.0)


def calculate_mood_score(
    movie: dict, mood: str, energy: str, positive_preferences: list[str]
) -> float:
    score = 0.5
    movie_text = (
        f"{movie.get('title', '')} {movie.get('overview', '')} "
        f"{' '.join(movie.get('genres', []))}"
    ).lower()

    mood_map = {
        "happy": ["comedy", "fun", "joy", "lighthearted", "bright"],
        "sad": ["emotional", "drama", "touching", "moving", "tear"],
        "lonely": ["human", "connection", "relationship", "alone", "soul"],
        "tired": ["light", "easy", "gentle", "calm", "relaxing"],
        "excited": ["thrilling", "action", "fast", "intense", "adventure"],
        "nostalgic": ["classic", "timeless", "memory", "retro", "journey"],
        "curious": ["mystery", "thoughtful", "mind", "discovery", "wonder"],
        "focused": ["deep", "complex", "intellectual", "challenging"],
    }

    mood_words = mood_map.get(mood, [])
    if mood_words:
        matches = sum(1 for w in mood_words if w in movie_text)
        score += matches * 0.08

    energy_map = {
        "low": ["slow", "gentle", "quiet", "peaceful", "calm"],
        "medium": ["balanced", "steady", "moderate", "engaging"],
        "high": ["fast", "intense", "thrilling", "action packed", "explosive"],
    }
    energy_words = energy_map.get(energy, [])
    if energy_words:
        matches = sum(1 for w in energy_words if w in movie_text)
        score += matches * 0.05

    return min(score, 1.0)


def calculate_context_score(
    movie: dict, intent: str, positive_preferences: list[str]
) -> float:
    score = 0.5
    movie_text = movie.get("overview", "").lower()

    intent_map = {
        "comfort_watch": ["heart", "warm", "feel good", "uplifting", "hopeful"],
        "exciting": ["thrill", "action", "adventure", "danger", "race"],
        "relax": ["gentle", "peaceful", "calm", "beautiful", "quiet"],
        "deep_think": ["complex", "thought", "philosophical", "mind", "reality"],
        "social": ["fun", "group", "friends", "celebratory", "entertaining"],
        "romantic": ["love", "romance", "relationship", "heart", "passion"],
    }

    intent_words = intent_map.get(intent, [])
    if intent_words:
        matches = sum(1 for w in intent_words if w in movie_text)
        score += matches * 0.1

    return min(score, 1.0)


def calculate_quality_score(movie: dict) -> float:
    vote_avg = float(movie.get("vote_average", 0)) / 10
    vote_count = int(movie.get("vote_count", 0))
    popularity = min(float(movie.get("popularity", 0)) / 500, 1)

    # Log-scaled vote count rewards well-known movies
    vote_trust = min(math.log10(max(vote_count, 1) + 1) / 4, 1.0)

    # Quality floor: penalize very low quality movies
    if vote_avg < 0.5:  # rating < 5.0
        return vote_avg * 0.3
    if vote_count < 50:
        vote_trust *= 0.5

    return vote_avg * 0.5 + popularity * 0.2 + vote_trust * 0.3


def calculate_novelty_score(
    movie: dict,
    watched_ids: set[int],
    recent_recommendations: set[int],
) -> float:
    movie_id = movie.get("id") or movie.get("movie_id")
    if movie_id in watched_ids:
        return -0.4
    if movie_id in recent_recommendations:
        return -0.3
    popularity = min(float(movie.get("popularity", 0)) / 500, 1)
    return 1 - popularity


def calculate_diversity_penalty(
    movie: dict, selected_movies: list[dict]
) -> float:
    if not selected_movies:
        return 0.0

    movie_genres = set(movie.get("genres", []))
    movie_text = movie.get("overview", "").lower()

    penalty = 0.0
    for selected in selected_movies:
        selected_genres = set(selected.get("genres", []))
        overlap = len(movie_genres & selected_genres)
        if overlap >= 3:
            penalty += 0.15
        elif overlap >= 2:
            penalty += 0.10

        selected_text = selected.get("overview", "").lower()
        if movie_text and selected_text and len(movie_text) > 50:
            ratio = SequenceMatcher(None, movie_text[:200], selected_text[:200]).ratio()
            if ratio > 0.6:
                penalty += 0.10

    return min(penalty / len(selected_movies), 0.3)


WEIGHTS = {
    "semantic": 0.30,
    "persona": 0.18,
    "mood": 0.15,
    "context": 0.10,
    "quality": 0.20,
    "novelty": 0.04,
    "diversity": 0.03,
}

BASE_SCORE = 0.0


def calculate_final_score(
    movie: dict,
    semantic_similarity: float,
    understanding: dict,
    persona: dict,
    positive_preferences: list[str],
    negative_preferences: list[str],
    watched_ids: set[int],
    disliked_ids: set[int],
    recent_recommendations: set[int],
    selected_movies: list[dict],
) -> float:

    semantic_score = calculate_semantic_score(semantic_similarity) * WEIGHTS["semantic"]
    persona_score = (
        calculate_persona_score(movie, persona, positive_preferences)
        * WEIGHTS["persona"]
    )
    mood_score = (
        calculate_mood_score(
            movie,
            understanding.get("mood", ""),
            understanding.get("energy", ""),
            positive_preferences,
        )
        * WEIGHTS["mood"]
    )
    context_score = (
        calculate_context_score(
            movie,
            understanding.get("intent", ""),
            positive_preferences,
        )
        * WEIGHTS["context"]
    )
    quality_score = calculate_quality_score(movie) * WEIGHTS["quality"]
    novelty_score = calculate_novelty_score(movie, watched_ids, recent_recommendations)
    novelty_weighted = max(novelty_score, -0.5) * WEIGHTS["novelty"]
    diversity_penalty = calculate_diversity_penalty(movie, selected_movies)
    diversity_score = (1 - diversity_penalty) * WEIGHTS["diversity"]

    final = (
        BASE_SCORE
        + semantic_score
        + persona_score
        + mood_score
        + context_score
        + quality_score
        + novelty_weighted
        + diversity_score
    )

    movie_id = movie.get("id") or movie.get("movie_id")
    if movie_id in watched_ids:
        final *= 0.6
    if movie_id in disliked_ids:
        final *= 0.3

    movie_text = (
        f"{movie.get('title', '')} {movie.get('overview', '')}"
    ).lower()
    for neg in negative_preferences:
        if neg.lower() in movie_text:
            final *= 0.5
            break

    return round(final, 4)
