# CinePersona API Reference

Base URL: `http://localhost:8000/api/v1`

All endpoints return JSON. No authentication required (dev mode).

## Core Endpoints

### POST /agent/recommend

Main recommendation endpoint. The CinePersonaAgent processes the query, retrieves candidates, ranks them, and returns the top 3.

**Request:**
```json
{
  "user_id": "user_abc123",
  "query": "I feel lonely and want emotional sci-fi but not depressing",
  "limit": 3
}
```

**Response:**
```json
{
  "session_id": "sess_a1b2c3d4e5f6",
  "understanding": {
    "mood": "lonely",
    "energy": "low",
    "intent": "comfort_watch",
    "positive_preferences": ["emotional", "science fiction", "hopeful"],
    "negative_preferences": ["depressing", "tragic"]
  },
  "confidence": 0.91,
  "recommendations": [
    {
      "movie_id": 329865,
      "title": "Arrival",
      "match_score": 94.2,
      "reason": "You wanted emotional science fiction without something overwhelmingly dark...",
      "poster_url": "https://image.tmdb.org/t/p/w500/...",
      "overview": "Linguistics professor Louise Banks...",
      "warnings": ["melancholic moments"]
    }
  ]
}
```

### POST /agent/chat

Continue a conversation. The agent uses the previous session context to refine recommendations.

**Request:**
```json
{
  "user_id": "user_abc123",
  "session_id": "sess_a1b2c3d4e5f6",
  "message": "Something faster and less emotional"
}
```

**Response:**
```json
{
  "session_id": "sess_a1b2c3d4e5f6",
  "message": "Got it — keeping the sci-fi preference, but increasing pace and reducing emotional intensity.",
  "recommendations": [
    {
      "movie_id": 155,
      "title": "The Dark Knight",
      "match_score": 87.5,
      "reason": "Fast-paced action with depth...",
      "poster_url": "https://image.tmdb.org/t/p/w500/...",
      "overview": "...",
      "warnings": []
    }
  ]
}
```

### POST /feedback

Record user feedback on a recommendation. Updates persona memory.

**Request:**
```json
{
  "user_id": "user_abc123",
  "movie_id": 329865,
  "action": "like"
}
```

**Allowed actions:**

| Action | Effect |
|--------|--------|
| `like` | +2 genre affinity, add themes to persona |
| `dislike` | -3 genre affinity, potentially lower darkness tolerance |
| `watched` | +1 genre affinity, marks as watched (avoid re-recommend) |
| `reject` | Strong temporary penalty, avoids similar |
| `save` | No persona change, saved for later |

**Response:**
```json
{
  "success": true,
  "message": "We'll remember you liked this!"
}
```

### GET /users/{user_id}/persona

Get the generated user persona.

**Response:**
```json
{
  "user_id": "user_abc123",
  "persona": {
    "name": "The Thoughtful Explorer",
    "description": "You prefer intellectually engaging stories with emotional depth and hopeful themes.",
    "favorite_moods": ["thoughtful", "emotional", "hopeful"],
    "favorite_themes": ["space", "human connection", "time"],
    "preferred_pace": "medium",
    "darkness_tolerance": 4,
    "complexity_preference": 8,
    "genre_affinities": {
      "Science Fiction": 8,
      "Drama": 7,
      "Romance": 5
    }
  }
}
```

---

## Movie Endpoints

### GET /movies/{movie_id}

Get detailed movie information from local corpus (falls back to TMDB). Returns `null` if not found in either source.

**Response (found):** `MovieDetail` object
```json
{
  "id": 329865,
  "title": "Arrival",
  "overview": "Linguistics professor Louise Banks...",
  "poster_path": "/pEzNVQfG8RavLc1Tqo...",
  "release_date": "2016-11-10",
  "vote_average": 7.6,
  "genres": ["Science Fiction", "Drama"]
}
```

**Response (not found):** `null`

### GET /movies/search?q=space&limit=20

Search the local movie corpus by title.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `q` | string | required | Search query |
| `limit` | int | 20 | Max results (max 50) |

### GET /movies/{movie_id}/similar?limit=10

Find semantically similar movies using Qdrant vector search.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `limit` | int | 10 | Max results (max 20) |

---

## User Endpoints

### GET /users/{user_id}/history

Get recommendation session history.

**Response:**
```json
{
  "user_id": "user_abc123",
  "history": [
    {
      "session_id": "sess_a1b2c3d4e5f6",
      "query": "I feel lonely and want emotional sci-fi...",
      "understanding": {"mood": "lonely", ...},
      "recommended_movie_ids": [329865, 155, 27205],
      "created_at": "2026-07-09T14:30:00"
    }
  ]
}
```

### DELETE /users/{user_id}/memory

Clear persona, feedback history, and session history for a user.

**Response:**
```json
{
  "success": true,
  "message": "Memory cleared."
}
```

---

## Health

### GET /health

```json
{
  "status": "ok",
  "service": "CinePersona"
}
```

---

## Error Responses

All endpoints return standard HTTP status codes:

| Code | Meaning |
|------|---------|
| 200 | Success |
| 422 | Validation error (check request body) |
| 500 | Internal server error |

Validation error example:
```json
{
  "detail": [
    {
      "loc": ["body", "query"],
      "msg": "String should have at least 3 characters",
      "type": "string_too_short"
    }
  ]
}
```
