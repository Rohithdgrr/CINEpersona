# CinePersona Example Walkthrough

A complete walkthrough of the agentic recommendation flow.

> **Note:** Examples use TMDB movie IDs (e.g., 329865 = Arrival). These may or may not exist in your local corpus depending on the TMDB fetch results. The search works with whatever movies are available.

---

## Scenario: Friday Night Movie

### Step 1 — User Input

User opens CinePersona and types:

```
I'm alone tonight and tired. I want emotional sci-fi,
but don't give me something depressing.
```

The frontend sends to `POST /api/v1/agent/recommend`:
```json
{
  "user_id": "user_a1b2c3",
  "query": "I'm alone tonight and tired. I want emotional sci-fi, but don't give me something depressing.",
  "limit": 3
}
```

### Step 2 — Agent Thinking Sequence

The UI shows 5 progressive stages:

```
CINEPERSONA IS THINKING

✓ Understanding your mood
● Reading your movie persona
○ Searching 5,000 movies
○ Ranking matches
○ Checking recommendation confidence
```

Each stage takes 500-1000ms, giving the user feedback that the agent is working through a pipeline.

### Step 3 — LLM Understanding

The agent calls the LLM with the query. The LLM returns:

```json
{
  "mood": "lonely",
  "energy": "low",
  "intent": "comfort_watch",
  "genres": ["science fiction"],
  "positive_preferences": ["emotional", "hopeful", "human connection"],
  "negative_preferences": ["depressing", "tragic", "extremely dark"]
}
```

### Step 4 — Persona Load

The agent loads user's memory from SQLite:

```json
{
  "name": "The Thoughtful Explorer",
  "favorite_themes": ["space", "time", "human connection"],
  "preferred_pace": "medium",
  "darkness_tolerance": 4,
  "complexity_preference": 8,
  "genre_affinities": {"Science Fiction": 7, "Drama": 6}
}
```

### Step 5 — Semantic Search

Agent builds an optimized query:

```
emotional hopeful science fiction human connection comfort discovery non-tragic
```

This is embedded with bge-small-en-v1.5 and searched against Qdrant. Results:

| Movie ID | Title | Cosine Similarity |
|----------|-------|-------------------|
| 329865 | Arrival | 0.96 |
| 155 | The Dark Knight | 0.82 |
| 27205 | Inception | 0.79 |
| 157336 | Interstellar | 0.78 |
| ... | ... | ... |

### Step 6 — Metadata Filtering

50 candidates are enriched from SQLite. Filters applied:

- Exclude 2 movies the user already watched
- Exclude 1 movie previously rejected
- Exclude 3 movies with mood conflicts (horror genre)

Result: 44 candidates.

### Step 7 — Ranking

Each movie scored deterministically:

```python
Arrival score = (
    0.96 * 0.35    # semantic
    + 0.88 * 0.20  # persona (matches space, human connection themes)
    + 0.85 * 0.15  # mood (lonely + hopeful)
    + 0.80 * 0.10  # context (comfort_watch)
    + 0.76 * 0.10  # quality (vote_average 7.6/10)
    + 0.60 * 0.05  # novelty (popular, but not recently seen)
    + 0.90 * 0.05  # diversity (unique theme)
)
# = 0.867
```

No penalty applied (not watched, not disliked, no mood conflict).

### Step 8 — Confidence Check

```
Top-3 scores: [0.867, 0.812, 0.774]
Average: 0.818
Confidence: 0.82
Threshold: 0.70 => PASS (no expansion needed)
```

### Step 9 — Diversity Pass

Top-3 ensures different themes:

1. **Arrival** — Language, time, human connection (score: 0.867)
2. **Interstellar** — Space, survival, family (score: 0.812)
3. **Her** — AI, love, loneliness (score: 0.774)

### Step 10 — LLM Explanation

For Arrival:

> "You wanted emotional science fiction without something overwhelmingly dark. Arrival matches your preference for thoughtful stories and human connection while keeping a hopeful emotional core — even with its melancholic moments."

### Step 11 — Response

```json
{
  "session_id": "sess_f6e5d4c3b2a1",
  "understanding": {
    "mood": "lonely",
    "energy": "low",
    "intent": "comfort_watch",
    "positive_preferences": ["emotional", "sci-fi", "hopeful"],
    "negative_preferences": ["depressing", "tragic"]
  },
  "confidence": 0.82,
  "recommendations": [
    {
      "movie_id": 329865,
      "title": "Arrival",
      "match_score": 94.2,
      "reason": "You wanted emotional science fiction...",
      "poster_url": "https://image.tmdb.org/t/p/w500/...",
      "overview": "Linguistics professor Louise Banks...",
      "warnings": ["melancholic moments"]
    },
    {
      "movie_id": 157336,
      "title": "Interstellar",
      "match_score": 87.1,
      "reason": "A grand space epic about love transcending time...",
      "poster_url": "https://image.tmdb.org/t/p/w500/...",
      "overview": "When Earth becomes uninhabitable...",
      "warnings": []
    },
    {
      "movie_id": 152601,
      "title": "Her",
      "match_score": 81.3,
      "reason": "A thoughtful exploration of connection and loneliness...",
      "poster_url": "https://image.tmdb.org/t/p/w500/...",
      "overview": "A lonely writer develops an unlikely relationship...",
      "warnings": ["emotional intensity"]
    }
  ]
}
```

### Step 12 — User Feedback

User clicks **Like** on Arrival:

```
POST /api/v1/feedback
{
  "user_id": "user_a1b2c3",
  "movie_id": 329865,
  "action": "like"
}
```

Agent updates persona:

```json
{
  "favorite_themes": ["space", "time", "human connection", "language"],
  "genre_affinities": {"Science Fiction": 9, "Drama": 7}
}
```

### Step 13 — Follow-up Chat

User types: "Something faster"

```
POST /api/v1/agent/chat
{
  "user_id": "user_a1b2c3",
  "session_id": "sess_f6e5d4c3b2a1",
  "message": "Something faster"
}
```

Agent understands the refinement, keeps sci-fi preference, increases energy, re-searches with updated query.

---

## Low Confidence Scenario

If the user asks something niche:

```
"I want a Mongolian historical epic with magical realism"
```

The initial search might return:

```
Top-3 scores: [0.45, 0.41, 0.38]
Confidence: 0.41
Threshold: 0.70 => FAIL
```

Agent expands query automatically:
```
"Mongolian historical epic magical realism fantasy adventure folklore"
```

Searches Qdrant again, merges new candidates, re-ranks:

```
New top-3 scores: [0.72, 0.68, 0.61]
Confidence: 0.67 => still below 0.70
```

Returns best available with lower confidence. The UI shows the confidence score transparently.
