import json
import re
import logging
from openai import AsyncOpenAI

from app.core.config import settings

logger = logging.getLogger(__name__)


def _get_client() -> AsyncOpenAI:
    if settings.llm_provider == "openrouter":
        return AsyncOpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=settings.openrouter_api_key,
        )
    elif settings.llm_provider == "nvidia":
        return AsyncOpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=settings.nvidia_api_key,
        )
    return AsyncOpenAI(api_key=settings.openrouter_api_key)


def _model_name() -> str:
    if settings.llm_provider == "openrouter":
        return settings.openrouter_model
    elif settings.llm_provider == "nvidia":
        return settings.nvidia_model
    return settings.openrouter_model


_client: AsyncOpenAI | None = None


def get_llm() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = _get_client()
    return _client


def _extract_json(text: str) -> str:
    """Extract JSON from LLM response, stripping markdown code fences if present."""
    # Try to find JSON inside ```json ... ``` or ``` ... ```
    fence_match = re.search(r"```(?:json)?\s*\n?(.*?)\n?\s*```", text, re.DOTALL)
    if fence_match:
        return fence_match.group(1).strip()
    # Try to find a JSON object directly
    brace_match = re.search(r"\{.*\}", text, re.DOTALL)
    if brace_match:
        return brace_match.group(0)
    return text.strip()


def _fallback_understanding(query: str) -> dict:
    """Build a basic understanding from keyword extraction when LLM is unavailable."""
    query_lower = query.lower()

    genre_keywords = {
        "comedy": ["comedy", "funny", "laugh", "hilarious", "humor"],
        "action": ["action", "fight", "battle", "hero", "superhero", "war"],
        "drama": ["drama", "emotional", "serious", "moving"],
        "horror": ["horror", "scary", "creepy", "terrifying", "ghost"],
        "romance": ["romance", "romantic", "love", "relationship"],
        "sci-fi": ["sci-fi", "science fiction", "space", "alien", "future"],
        "thriller": ["thriller", "suspense", "mystery", "detective"],
        "animation": ["animated", "animation", "cartoon", "pixar", "disney"],
        "adventure": ["adventure", "quest", "journey", "explore"],
        "fantasy": ["fantasy", "magic", "wizard", "mythical", "dragon"],
    }
    mood_keywords = {
        "happy": ["happy", "fun", "cheerful", "upbeat", "joyful", "good"],
        "sad": ["sad", "cry", "melancholy", "depressed", "emotional"],
        "tired": ["tired", "chill", "relax", "lazy", "calm", "cozy"],
        "excited": ["excited", "thrilling", "pumped", "intense", "adrenaline"],
        "lonely": ["lonely", "alone", "solitude"],
        "nostalgic": ["nostalgic", "classic", "old", "retro", "childhood"],
        "curious": ["curious", "thought-provoking", "mind-bending", "intellectual"],
    }

    genres = []
    for genre, words in genre_keywords.items():
        if any(w in query_lower for w in words):
            genres.append(genre)

    mood = "happy"
    for m, words in mood_keywords.items():
        if any(w in query_lower for w in words):
            mood = m
            break

    energy_map = {
        "tired": "low", "chill": "low", "relax": "low", "calm": "low",
        "excited": "high", "thrilling": "high", "intense": "high",
        "action": "high", "adrenaline": "high",
    }
    energy = "medium"
    for word, eng in energy_map.items():
        if word in query_lower:
            energy = eng
            break

    intent_map = {
        "happy": "comfort_watch", "fun": "comfort_watch", "tired": "relax",
        "excited": "exciting", "curious": "deep_think", "romantic": "romantic",
        "sad": "comfort_watch",
    }
    intent = intent_map.get(mood, "comfort_watch")

    positive = [w for w in query_lower.split() if len(w) > 3][:5]

    return {
        "mood": mood,
        "energy": energy,
        "intent": intent,
        "genres": genres or ["drama"],
        "positive_preferences": positive,
        "negative_preferences": [],
    }


async def chat_completion(
    system_prompt: str,
    user_prompt: str,
    response_format: type | None = None,
    temperature: float = 0.3,
) -> str:
    client = get_llm()
    kwargs = {
        "model": _model_name(),
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": temperature,
    }
    if response_format:
        kwargs["response_format"] = {"type": "json_object"}

    response = await client.chat.completions.create(**kwargs)
    return response.choices[0].message.content or ""


async def understand_query(query: str) -> dict:
    system_prompt = """You extract structured movie recommendation context from user queries.
Return JSON with these fields:
- mood: string (e.g. "lonely", "happy", "tired")
- energy: string ("low", "medium", "high")
- intent: string (e.g. "comfort_watch", "exciting", "relax", "deep_think", "romantic", "social")
- genres: list of strings
- positive_preferences: list of strings (what they want)
- negative_preferences: list of strings (what they want to avoid)

Return ONLY valid JSON. No markdown. No explanation."""

    max_retries = 2
    last_error = None

    for attempt in range(max_retries + 1):
        try:
            content = await chat_completion(
                system_prompt=system_prompt,
                user_prompt=f"Analyze this movie request:\n\n{query}",
                response_format=dict,
                temperature=0.3,
            )
            cleaned = _extract_json(content)
            result = json.loads(cleaned)

            # Validate expected keys exist, fill defaults for missing ones
            result.setdefault("mood", "")
            result.setdefault("energy", "medium")
            result.setdefault("intent", "comfort_watch")
            result.setdefault("genres", [])
            result.setdefault("positive_preferences", [])
            result.setdefault("negative_preferences", [])

            return result

        except json.JSONDecodeError as e:
            last_error = e
            logger.warning(
                "understand_query JSON parse failed (attempt %d/%d): %s | raw: %s",
                attempt + 1, max_retries + 1, e,
                content[:200] if 'content' in dir() else "N/A",
            )
        except Exception as e:
            last_error = e
            logger.warning(
                "understand_query LLM call failed (attempt %d/%d): %s",
                attempt + 1, max_retries + 1, e,
            )

    # All retries exhausted — use keyword-based fallback
    logger.error(
        "understand_query failed after %d attempts, using fallback. Last error: %s",
        max_retries + 1, last_error,
    )
    return _fallback_understanding(query)


async def generate_explanation(
    movie_title: str,
    movie_overview: str,
    user_query: str,
    understanding: dict,
    persona: dict,
    match_score: float,
) -> str:
    system_prompt = """You explain why a movie was recommended based on the user's request, preferences, and persona.
Keep it conversational, personal, and 2-3 sentences.
Reference specific details from the movie overview.
Do NOT invent facts about the movie."""

    user_prompt = f"""User said: "{user_query}"

Movie: {movie_title}
Overview: {movie_overview}
Match Score: {match_score}%

Understanding: {json.dumps(understanding)}
User Persona: {json.dumps(persona)}

Explain why this movie fits."""

    try:
        return await chat_completion(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.5,
        )
    except Exception as e:
        logger.warning("generate_explanation failed: %s", e)
        return f"This movie matches your request with a {match_score}% score based on your mood, preferences, and genre interests."


async def chat_response(
    session_history: list[dict],
    user_message: str,
) -> str:
    system_prompt = """You are CinePersona, an AI movie companion.
You help users find movies based on their mood and preferences.
Keep responses concise and focused on helping them find the right movie."""

    messages = [
        {"role": "system", "content": system_prompt},
        *session_history,
        {"role": "user", "content": user_message},
    ]

    client = get_llm()
    try:
        response = await client.chat.completions.create(
            model=_model_name(),
            messages=messages,
            temperature=0.5,
        )
        return response.choices[0].message.content or ""
    except Exception as e:
        logger.warning("chat_response failed: %s", e)
        return "I'm having trouble processing that. Could you try rephrasing your request?"


async def generate_persona_description(persona: dict) -> str:
    system_prompt = """Based on the user's movie preferences, generate a short persona name and description.
Return JSON with "name" (short persona title like "The Thoughtful Explorer") and "description" (1-2 sentence bio)."""

    return await chat_completion(
        system_prompt=system_prompt,
        user_prompt=f"Generate a persona for this user profile:\n{json.dumps(persona)}",
        temperature=0.5,
    )
