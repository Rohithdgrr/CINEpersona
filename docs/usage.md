# CinePersona Usage Guide

## Quick Start

### Prerequisites

- Python 3.14+
- Node.js 18+
- TMDB API key (free: https://www.themoviedb.org/settings/api)
- OpenRouter API key (free credits: https://openrouter.ai)

### 1. Backend Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Configure environment:

```bash
copy .env.example .env
```

Edit `.env`:
```ini
TMDB_API_KEY=your_tmdb_api_key_here
OPENROUTER_API_KEY=sk-or-your_key_here
```

### 2. Seed Data

```bash
# Fetch 5000+ movies from TMDB into local SQLite
python -m app.scripts.fetch_corpus

# Compute embeddings and store in Qdrant
python -m app.scripts.build_embeddings
```

### 3. Start Backend

```bash
uvicorn app.main:app --reload
```

API available at: http://localhost:8000/docs

### 4. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend available at: http://localhost:5173

API calls from the frontend are proxied through Vite (`/api` → `http://127.0.0.1:8000`), so no CORS issues in development. Axios has a 60-second timeout to accommodate slow LLM calls.

---

## Writing Good Queries

CinePersona works best with natural language. The LLM extracts mood, energy, intent, and preferences from your text.

### Examples That Work Well

| Query | What happens |
|-------|-------------|
| "I'm tired and want something easy to watch" | Low energy, comfort intent, light movies |
| "A movie that feels like Interstellar" | Semantic similarity to Interstellar via Qdrant |
| "Watching with 3 friends. Something funny." | Social intent, comedy genre, group-friendly |
| "I feel lonely but don't want a sad movie" | Lonely mood, comfort intent, avoids depressing |
| "Something intellectually stimulating" | High complexity, deep think intent |
| "Date night movie, romantic but not cheesy" | Romantic intent, avoids cliches |

### What to Avoid

- Very short queries like "movie" or "good film" (< 3 chars rejected)
- Very specific plot requests (the agent searches by theme, not plot)
- Non-movie requests

---

## Feedback Loop

Each interaction trains your persona:

| Action | Effect |
|--------|--------|
| **Like** ❤️ | Boosts genre affinity +2, adds themes to persona |
| **Dislike** ✕ | Reduces genre affinity -3, may lower darkness tolerance |
| **Watched** ✓ | +1 genre affinity, prevents duplicate recommendations |
| **Reject** ✕ | Strong temporary penalty, avoids similar movies |
| **Save** 🔖 | No persona change, persists for later |

Over time, the agent learns your taste and requires fewer queries to find the right movie.

---

## Frontend Features

### Agent Page (/)

The main interaction screen:
1. Type your mood or click a mood preset chip
2. Watch the agent think through 5 stages
3. View your #1 recommendation as a hero card
4. See 2 alternative picks below
5. Like, Watched, Skip, or Save each movie
6. Refine with natural language: "Something faster"

### Persona Page (/persona)

View your learned preferences:
- Persona name and description (LLM-generated)
- Genre affinity chart (horizontal bars)
- Theme tags (space, human connection, etc.)
- Watching style (pace, complexity, darkness tolerance)

### Memory Page (/memory)

Timeline of all past recommendation sessions:
- Each query shown with date
- Extracted mood and preferences displayed
- Visual demonstration of persistent agent memory

---

## Development Mode

### Running Without LLM

If you don't have an OpenRouter key, the deterministic ranking still works — just `understand_query()` and `generate_explanation()` will fail. You can:

1. Set `OPENROUTER_API_KEY` to a dummy value
2. The server starts but LLM calls return errors
3. The frontend shows "Could not reach the movie agent"

### Running Without TMDB Data

The app works with an empty corpus — Qdrant just returns 0 results. To test without fetching:

1. Start the server
2. `GET /api/v1/movies/search?q=test` returns empty
3. `POST /api/v1/agent/recommend` returns empty recommendations

---

## Testing

```bash
# Backend E2E tests (73 tests, ASGI transport — no server needed)
cd backend
python test_cinepersona.py

# Frontend build check
cd frontend
npm run build
```

---

## Production Considerations

For production deployment:

1. **PostgreSQL** replaces SQLite for concurrent access
2. **Supabase** for managed PostgreSQL + auth
3. **Docker Qdrant** instead of in-memory for persistence at scale
4. **Authentication** with JWT or Supabase Auth
5. **Rate limiting** on /agent/recommend endpoint
6. **Caching** with Redis for frequent queries
7. **Monitoring** with OpenTelemetry
