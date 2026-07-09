import numpy as np


def select_diverse_top_k(
    ranked_movies: list[dict],
    k: int = 3,
    embeddings: dict[int, np.ndarray] | None = None,
) -> list[dict]:
    if not ranked_movies:
        return []

    if len(ranked_movies) <= k:
        return ranked_movies

    selected = [ranked_movies[0]]
    remaining = ranked_movies[1:]

    while len(selected) < k and remaining:
        best_idx = None
        best_score = -float("inf")

        for i, candidate in enumerate(remaining):
            base_score = candidate.get("score", 0)
            diversity_bonus = 0.0
            for sel in selected:
                cg = set(candidate.get("genres", []))
                sg = set(sel.get("genres", []))
                genre_overlap = len(cg & sg)
                if genre_overlap <= 1:
                    diversity_bonus += 0.05
                if genre_overlap >= 3:
                    diversity_bonus -= 0.05

                if embeddings:
                    cid = candidate.get("id") or candidate.get("movie_id")
                    sid = sel.get("id") or sel.get("movie_id")
                    if cid in embeddings and sid in embeddings:
                        sim = float(
                            np.dot(embeddings[cid], embeddings[sid])
                        )
                        if sim > 0.85:
                            diversity_bonus -= 0.1
                        elif sim < 0.5:
                            diversity_bonus += 0.05

            combined = base_score + diversity_bonus
            if combined > best_score:
                best_score = combined
                best_idx = i

        if best_idx is not None:
            selected.append(remaining.pop(best_idx))
        else:
            break

    return selected
