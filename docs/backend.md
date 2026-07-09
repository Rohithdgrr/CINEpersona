# CinePersona Backend

FastAPI + SQLite + Qdrant + Sentence Transformers single-agent backend for persona-aware movie recommendations.

## Architecture

```
FastAPI Gateway
       │
       ▼
CinePersonaAgent (single agent)
       │
    ┌──┼──┐
    │  │  │
    ▼  ▼  ▼
 LLM  RAG Memory
      │
      ▼
   Qdrant
      │
      ▼
   SQLite
      │
      ▼
   TMDB
```

## Directory Structure

```
backend/
├── app/
│   ├── main.py                    # FastAPI app, lifespan, CORS, router wiring
│   ├── agent/
│   │   ├── cinepersona_agent.py   # Single agent: run -> understand -> retrieve -> rank -> explain
│   │   ├── prompts.py             # LLM prompt templates
│   │   └── state.py               # CinePersonaState TypedDict
│   ├── rag/
│   │   ├── embeddings.py          # SentenceTransformer(bge-small-en-v1.5)
│   │   └── retriever.py           # Qdrant in-memory client
│   ├── ranking/
│   │   ├── scorer.py              # Deterministic weighted scoring + penalties
│   │   ├── confidence.py          # 0.70 confidence threshold
│   │   └── diversity.py           # Genre/embedding diversity for top-3
│   ├── tools/
│   │   ├── tmdb_tool.py           # TMDB movie detail fetcher
│   │   ├── corpus_tool.py         # Local SQLite movie queries
│   │   └── memory_tool.py         # Persona load/update from feedback
│   ├── services/
│   │   ├── llm_service.py         # OpenRouter/NVIDIA OpenAI-compatible client
│   │   ├── tmdb.py                # TMDB API wrapper (popular, search, discover)
│   │   └── movie_service.py       # Business logic for movie queries
│   ├── db/
│   │   ├── database.py            # Async SQLAlchemy engine + session
│   │   ├── models.py              # Movie, User, Persona, Feedback, Session
│   │   └── repositories.py        # CRUD for all entities
│   ├── schemas/
│   │   ├── movie.py               # Movie detail/search schemas
│   │   ├── recommendation.py      # Recommend/chat request/response schemas
│   │   └── user.py                # User persona/history schemas
│   ├── api/
│   │   └── v1/
│   │       ├── router.py          # Aggregate v1 routes
│   │       ├── agent.py           # POST /agent/recommend, POST /agent/chat
│   │       ├── movies.py          # GET /movies/{id}, /search, /{id}/similar
│   │       ├── feedback.py        # POST /feedback
│   │       ├── users.py           # GET /users/{id}/persona, /history, DELETE /memory
│   │       └── health.py          # GET /health
│   └── scripts/
│       ├── fetch_corpus.py        # Fetch 250 pages of movies from TMDB into SQLite
│       └── build_embeddings.py    # Compute embeddings + upsert to Qdrant
└── tests/
```

## Key Technologies

| Component | Technology |
|-----------|-----------|
| Framework | FastAPI |
| Database | SQLite (via SQLAlchemy async + aiosqlite) |
| Vector Store | Qdrant (in-memory, persisted to disk) |
| Embeddings | BAAI/bge-small-en-v1.5 (384-dim) |
| LLM | OpenRouter (OpenAI-compatible) or NVIDIA |
| HTTP | httpx (TMDB client) |
| Validation | Pydantic v2 |

## CinePersonaAgent

The single agent orchestrates the full recommendation pipeline:

```python
async def run(self, user_id: str, query: str, limit: int = 3):
    # 1. Load/create user + update last_active
    # 2. Load persona memory from SQLite
    # 3. LLM understands query -> mood, energy, intent, preferences
    # 4. Build semantic search query -> embed -> Qdrant top-50
    # 5. Enrich candidates from SQLite (genres, metadata)
    # 6. Deterministic ranking (semantic 35%, persona 20%, mood 15%, etc.)
    # 7. Confidence check (threshold 0.70)
    # 8. If low confidence: expand search -> re-retrieve -> re-rank
    # 9. Diversity pass for top-3
    # 10. LLM generates explanations for each movie
    # 11. Save session to SQLite
    # 12. Return response
```

## Ranking Formula

```python
final_score = (
    semantic_score * 0.35
    + persona_score * 0.20
    + mood_score * 0.15
    + context_score * 0.10
    + quality_score * 0.10
    + novelty_score * 0.05
    + diversity_score * 0.05
)
```

Penalties applied after base score:
- Already watched: -40%
- User disliked: -70%
- Mood conflict (negative preference matches): -50%
- Recently rejected: -80%
- Repeated franchise: -15%

## Environment Variables

```ini
TMDB_API_KEY=your_tmdb_api_key
TMDB_BASE_URL=https://api.themoviedb.org/3
FRONTEND_ORIGIN=http://localhost:5173

LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=sk-or-...
OPENROUTER_MODEL=openai/gpt-4o-mini

EMBEDDING_MODEL=BAAI/bge-small-en-v1.5
QDRANT_PATH=./qdrant_storage
```

## Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# Copy and fill in your API keys
copy .env.example .env

# Fetch movie corpus from TMDB (optional, ~250 pages)
python -m app.scripts.fetch_corpus

# Build embeddings for all movies in the corpus
python -m app.scripts.build_embeddings

# Start the server
uvicorn app.main:app --reload
```

## Design Decisions

- **Single agent**: One CinePersonaAgent class with capabilities (understand, retrieve, rank, explain) — not separate agents
- **Deterministic ranking**: LLM only understands queries and explains results; scoring is pure Python
- **Confidence loop**: If confidence < 0.70, the same agent searches again with an expanded query
- **Persona memory**: Stored as JSON in SQLite, updated on each feedback action
- **Backward compatibility**: Old /api/ routes still work alongside new /api/v1/ routes

## Known Fixes

| Issue | Fix |
|-------|-----|
| Qdrant `search()` removed in qdrant-client ≥1.12 | Use `client.query_points()` instead of `client.search()` |
| Concurrent user creation UNIQUE constraint | `get_or_create_user` uses try/except with rollback + retry |
| Movie detail returns `None` for missing films | Response model typed as `MovieDetail \| None` to pass validation |
| Qdrant file lock prevents concurrent access | Only one process at a time; ASGI transport tests avoid port conflicts |
