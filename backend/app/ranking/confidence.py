from app.core.config import settings


def get_threshold() -> float:
    return settings.confidence_threshold


def calculate_confidence(ranked_movies: list[dict]) -> float:
    if not ranked_movies:
        return 0.0
    top_scores = [m.get("score", 0) for m in ranked_movies[:3]]
    if not top_scores:
        return 0.0
    avg_score = sum(top_scores) / len(top_scores)
    normalized = min(avg_score / 1.0, 1.0)
    return round(normalized, 2)


def is_confident(confidence: float) -> bool:
    return confidence >= get_threshold()
