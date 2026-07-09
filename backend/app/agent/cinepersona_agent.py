import json
import uuid
import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Session as SessionModel
from app.db import repositories
from app.services.llm_service import understand_query, generate_explanation, chat_response
from app.rag.embeddings import embed_text
from app.rag.retriever import search_by_vector, get_collection_count
from app.ranking.scorer import calculate_final_score
from app.ranking.confidence import calculate_confidence, is_confident
from app.ranking.diversity import select_diverse_top_k
from app.tools.corpus_tool import get_movies_by_ids, get_movie_by_id
from app.tools.memory_tool import load_persona
from app.core.config import settings

logger = logging.getLogger(__name__)


class CinePersonaAgent:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def run(
        self,
        user_id: str,
        query: str,
        limit: int = 3,
    ) -> dict:
        logger.info("Agent run: user=%s query=%s", user_id, query[:80])
        await repositories.get_or_create_user(self.db, user_id)
        await repositories.update_user_active(self.db, user_id)
        await repositories.cleanup_old_sessions(self.db, days=30)

        persona = await load_persona(self.db, user_id)
        understanding = await understand_query(query)
        logger.info("Understanding: mood=%s intent=%s", understanding.get("mood"), understanding.get("intent"))

        positive = understanding.get("positive_preferences", [])
        negative = understanding.get("negative_preferences", [])
        mood = understanding.get("mood", "")
        energy = understanding.get("energy", "")

        search_query = self._build_search_query(understanding)
        query_vec = embed_text(search_query)
        results = search_by_vector(query_vec, top_k=50)
        logger.info("Qdrant returned %d results", len(results))
        candidate_ids = [mid for mid, _ in results]
        id_to_score = dict(results)

        candidates = await get_movies_by_ids(self.db, candidate_ids)

        # Filter out low-quality candidates
        candidates = [
            m for m in candidates
            if m.get("overview", "").strip()
            and float(m.get("vote_average", 0)) >= 4.0
            and int(m.get("vote_count", 0)) >= 20
        ]

        watched_ids = await repositories.get_watched_movie_ids(self.db, user_id)
        disliked_ids = await repositories.get_disliked_movie_ids(self.db, user_id)

        ranked = self._rank_candidates(
                candidates=candidates,
                id_to_score=id_to_score,
                understanding=understanding,
                persona=persona,
                positive=positive,
                negative=negative,
                watched_ids=watched_ids,
                disliked_ids=disliked_ids,
                recent_recommendations=set(),
            )

        confidence = calculate_confidence(ranked)
        logger.info("Confidence: %.2f (threshold=%.2f)", confidence, settings.confidence_threshold)

        if not is_confident(confidence):
            expanded_query = self._expand_search_query(understanding)
            expanded_vec = embed_text(expanded_query)
            extra_results = search_by_vector(expanded_vec, top_k=30)
            extra_ids = [mid for mid, _ in extra_results if mid not in id_to_score]
            extra_candidates = await get_movies_by_ids(self.db, extra_ids)
            extra_id_to_score = dict(extra_results)

            candidates.extend(extra_candidates)
            id_to_score.update(extra_id_to_score)

            ranked = self._rank_candidates(
                candidates=candidates,
                id_to_score=id_to_score,
                understanding=understanding,
                persona=persona,
                positive=positive,
                negative=negative,
                watched_ids=watched_ids,
                disliked_ids=disliked_ids,
                recent_recommendations=set(),
            )
            confidence = calculate_confidence(ranked)

        diverse = select_diverse_top_k(ranked, k=limit)

        session_id = f"sess_{uuid.uuid4().hex[:12]}"

        recommendations = []
        for item in diverse:
            movie = item["movie"]
            score = item["score"]
            reason = await generate_explanation(
                movie_title=movie.get("title", ""),
                movie_overview=movie.get("overview", ""),
                user_query=query,
                understanding=understanding,
                persona=persona,
                match_score=round(score * 100, 1),
            )
            warnings = self._detect_warnings(movie, understanding)
            poster = movie.get("poster_path", "")
            backdrop = movie.get("backdrop_path", "")
            poster_url = (
                f"https://image.tmdb.org/t/p/w500{poster}" if poster else ""
            )
            backdrop_url = (
                f"https://image.tmdb.org/t/p/w780{backdrop}" if backdrop else ""
            )
            recommendations.append({
                "movie_id": movie.get("id"),
                "title": movie.get("title", ""),
                "match_score": round(score * 100, 1),
                "reason": reason,
                "poster_url": poster_url,
                "backdrop_url": backdrop_url,
                "overview": movie.get("overview", ""),
                "warnings": warnings,
            })

        await self._save_session(
            session_id=session_id,
            user_id=user_id,
            query=query,
            understanding=understanding,
            movie_ids=[r["movie_id"] for r in recommendations],
        )

        logger.info("Agent done: user=%s session=%s movies=%d", user_id, session_id, len(recommendations))

        return {
            "session_id": session_id,
            "understanding": understanding,
            "confidence": confidence,
            "recommendations": recommendations,
        }

    async def chat(
        self,
        user_id: str,
        session_id: str,
        message: str,
    ) -> dict:
        session = await repositories.get_session(self.db, session_id)
        if session:
            try:
                prev_understanding = json.loads(session.understanding_json)
            except (json.JSONDecodeError, TypeError):
                prev_understanding = {}
            chat_history = list(session.chat_messages or [])
            prev_query = session.query or ""
        else:
            prev_understanding = {}
            chat_history = []
            prev_query = ""

        response_text = await chat_response(
            session_history=chat_history,
            user_message=message,
        )

        updated_messages = chat_history + [
            {"role": "user", "content": message},
            {"role": "assistant", "content": response_text},
        ]
        await repositories.update_session_messages(self.db, session_id, updated_messages)

        new_query = message if not prev_query else f"{prev_query} {message}"
        result = await self.run(user_id=user_id, query=new_query, limit=3)

        return {
            "session_id": session_id,
            "message": response_text,
            "recommendations": result["recommendations"],
        }

    def _build_search_query(self, understanding: dict) -> str:
        parts = []
        genres = understanding.get("genres", [])
        positive = understanding.get("positive_preferences", [])

        if genres:
            parts.append(" ".join(genres))
        if positive:
            parts.append(" ".join(positive))

        intent = understanding.get("intent", "")
        if intent == "comfort_watch":
            parts.append("heartwarming uplifting feel good")
        elif intent == "exciting":
            parts.append("thrilling action packed adventure")
        elif intent == "relax":
            parts.append("gentle peaceful calming")
        elif intent == "deep_think":
            parts.append("thoughtful complex philosophical mind bending")

        energy = understanding.get("energy", "")
        if energy == "low":
            parts.append("slow paced gentle")
        elif energy == "high":
            parts.append("fast paced intense")

        return " ".join(parts) or "popular movie"

    def _expand_search_query(self, understanding: dict) -> str:
        positive = understanding.get("positive_preferences", [])
        genres = understanding.get("genres", [])
        alternatives = {
            "science fiction": "sci-fi futuristic space technology",
            "comedy": "humorous lighthearted fun entertaining",
            "drama": "emotional character driven story",
            "action": "adventure hero rescue thrilling",
            "horror": "scary suspenseful frightening",
            "romance": "love story romantic relationship",
        }

        parts = []
        for g in genres:
            if g.lower() in alternatives:
                parts.append(alternatives[g.lower()])
            else:
                parts.append(g)

        parts.append(" ".join(positive))
        parts.append("critically acclaimed award winning")

        return " ".join(parts)

    def _rank_candidates(
        self,
        candidates: list[dict],
        id_to_score: dict[int, float],
        understanding: dict,
        persona: dict,
        positive: list[str],
        negative: list[str],
        watched_ids: set[int],
        disliked_ids: set[int],
        recent_recommendations: set[int],
    ) -> list[dict]:
        ranked = []
        for movie in candidates:
            movie_id = movie.get("id")
            semantic_sim = id_to_score.get(movie_id, 0)

            score = calculate_final_score(
                movie=movie,
                semantic_similarity=semantic_sim,
                understanding=understanding,
                persona=persona,
                positive_preferences=positive,
                negative_preferences=negative,
                watched_ids=watched_ids,
                disliked_ids=disliked_ids,
                recent_recommendations=recent_recommendations,
                selected_movies=[m["movie"] for m in ranked],
            )
            ranked.append({"movie": movie, "score": score})

        ranked.sort(key=lambda x: x["score"], reverse=True)
        return ranked

    def _detect_warnings(self, movie: dict, understanding: dict) -> list[str]:
        warnings = []
        overview = movie.get("overview", "").lower()
        mood = understanding.get("mood", "")
        negative = understanding.get("negative_preferences", [])

        mood_warnings = {
            "sad": ["dark", "tragic", "death", "grief"],
            "lonely": ["alone", "isolation", "abandoned"],
            "tired": ["complex", "confusing", "long"],
        }
        mood_keywords = mood_warnings.get(mood, [])
        current_warnings = [w for w in mood_keywords if w in overview]
        warnings.extend(current_warnings)

        trait_warnings = []
        for neg in negative:
            if neg in overview:
                trait_warnings.append(neg)
        warnings.extend(trait_warnings[:2])

        return list(set(warnings))

    async def _save_session(
        self,
        session_id: str,
        user_id: str,
        query: str,
        understanding: dict,
        movie_ids: list[int],
    ):
        session = SessionModel(
            id=session_id,
            user_id=user_id,
            query=query,
            understanding_json=json.dumps(understanding),
            recommended_movie_ids=json.dumps(movie_ids),
        )
        await repositories.save_session(self.db, session)
