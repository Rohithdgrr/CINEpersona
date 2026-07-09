# CinePersona Workflow

## Agent Architecture

```
                         USER
                           │
                           ▼
                  React TypeScript UI
                           │
                           ▼
              POST /api/v1/agent/recommend
                           │
                           ▼
                    FastAPI Gateway
                           │
                           ▼
                 CINEPERSONA AGENT
                           │
                           ▼
               ┌─ LOAD SESSION ────┐
               │─ LOAD USER MEMORY │
               │─ UNDERSTAND QUERY │
               └───────────────────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
            Mood         Intent       Context
              │            │            │
              └────────────┼────────────┘
                           ▼
                   QUERY PLANNING
                           │
                           ▼
                 SEMANTIC RETRIEVAL
                           │
                         Qdrant
                           │
                           ▼
                    TOP 50 MOVIES
                           │
                           ▼
                  METADATA FILTERING
                           │
                       SQLite
                           │
                           ▼
                    20–30 MOVIES
                           │
                           ▼
                    PERSONA RANKING
                           │
                           ▼
                    TOP 10 MOVIES
                           │
                           ▼
                  CONFIDENCE CHECK
                           │
                    ┌──────┴──────┐
                    │             │
                 < 0.70         ≥ 0.70
                    │             │
                    ▼             │
               EXPAND SEARCH      │
                    │             │
                    ▼             │
              NEW CANDIDATES      │
                    │             │
                    └──────┬──────┘
                           ▼
                    DIVERSITY PASS
                           │
                           ▼
                     TOP 3 MOVIES
                           │
                           ▼
                 GENERATE EXPLANATION
                           │
                           ▼
                     SAVE SESSION
                           │
                           ▼
                      RETURN JSON
                           │
                           ▼
                    REACT RESULTS UI
                           │
                           ▼
                  USER FEEDBACK (like/dislike)
                           │
                           ▼
                  UPDATE PERSONA WEIGHTS
                           │
                           ▼
            ┌── BETTER NEXT RECOMMENDATION ──┐
            └────────────────────────────────┘
```

## Agent Capabilities

The single `CinePersonaAgent` has 6 capabilities, not separate agents:

```python
class CinePersonaAgent:
    async def run(self, user_id, query, limit):
        # Capability 1: Understand user intent via LLM
        understanding = await self.understand_user(query)

        # Capability 2: Load persistent persona memory
        memory = await self.get_user_memory(user_id)

        # Capability 3: Retrieve candidates via RAG
        candidates = await self.retrieve_movies(understanding, memory)

        # Capability 4: Rank deterministically
        ranked = self.rank_movies(candidates, understanding, memory)

        # Capability 5: Confidence check + expand if needed
        confidence = self.calculate_confidence(ranked)
        if confidence < 0.7:
            ranked = await self.expand_search_and_rerank(...)

        # Capability 6: Explain recommendations via LLM
        recommendations = await self.explain(ranked[:3], understanding)
        return recommendations
```

## Data Flow Detail

### Request Processing
```
User Query
    │
    ▼
FastAPI validates (Pydantic)
    │
    ▼
CinePersonaAgent.run()
    │
    ├── repositories.get_or_create_user(db, user_id)
    ├── repositories.update_user_active(db, user_id)
    ├── memory_tool.load_persona(db, user_id)
    ├── llm_service.understand_query(query)
    ├── agent._build_search_query(understanding)
    ├── embeddings.embed_text(search_query)
    ├── retriever.search_by_vector(query_vec, top_k=50)
    ├── corpus_tool.get_movies_by_ids(db, candidate_ids)
    ├── repositories.get_watched_movie_ids(db, user_id)
    ├── repositories.get_disliked_movie_ids(db, user_id)
    ├── ranking._rank_candidates(...)
    ├── confidence.calculate_confidence(ranked)
    ├── [if < 0.7]: agent._expand_search_query + retry
    ├── diversity.select_diverse_top_k(ranked, k=limit)
    ├── llm_service.generate_explanation(...)  (for each of top 3)
    ├── agent._save_session(...)
    └── return response dict
```

### Feedback Processing
```
User clicks "Like" on Movie
    │
    ▼
POST /api/v1/feedback
    │
    ├── repositories.add_feedback(db, user_id, movie_id, "like")
    ├── corpus_tool.get_movie_by_id(db, movie_id)
    ├── memory_tool.update_persona_from_feedback(db, user_id, movie, "like")
    │       │
    │       ├── Extract themes from movie overview
    │       ├── Update genre_affinities (+2 for liked genres)
    │       ├── Add themes to favorite_themes list
    │       └── repositories.save_persona(db, user_id, updated_persona)
    │
    └── return { success: true }
```

### Chat Processing
```
User types "Something faster"
    │
    ▼
POST /api/v1/agent/chat
    │
    ├── repositories.get_session(db, session_id)
    ├── llm_service.chat_response(session_history, message)
    ├── Combine previous query + new message
    ├── CinePersonaAgent.run(user_id, combined_query, limit=3)
    └── return { message, recommendations }
```

## State Machine

The agent's thinking follows a strict state machine:

```
IDLE → UNDERSTANDING → MEMORY → SEARCHING → RANKING → CONFIDENCE → DONE
                                                                      │
                                                           ┌──────────┴──────────┐
                                                           │                    │
                                                      confidence          confidence   (or ERROR on API failure)
                                                      >= 0.70             < 0.70
                                                           │                    │
                                                        DONE              SEARCHING (again)

ERROR ← any step can transition here on API/network failure
```

The frontend renders each state as a visual stage with checkmarks and spinners. On API failure, the agent transitions to `ERROR`, which shows a "Try Again" button instead of recommendations.

## Memory Architecture

```
User Feedback (like/dislike/watched/reject)
         │
         ▼
  memory_tool.update_persona_from_feedback()
         │
         ├── _extract_themes(overview, title) → [space, time, human_connection]
         ├── Updates genre_affinities dict
         ├── Adjusts darkness_tolerance, complexity_preference
         │
         ▼
  repositories.save_persona(db, user_id, persona_json)
         │
         ▼
  SQLite "personas" table (JSON column)
         │
         ▼
  Next query → load_persona() → influences ranking
```

## Learning Loop

```
┌─────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│   USER QUERY → AGENT UNDERSTAND → RETRIEVE → RANK → EXPLAIN            │
│                                                                         │
│   USER FEEDBACK → UPDATE PERSONA → BETTER NEXT RECOMMENDATION          │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

Each feedback action creates a tighter feedback loop:

1. **First query**: Agent uses default persona, TMDB quality signals
2. **User likes movie A**: Agent learns "user likes thoughtful sci-fi"
3. **Second query**: Agent weights thoughtful sci-fi higher
4. **User dislikes movie B**: Agent learns "user avoids dark horror"
5. **Third query**: Agent automatically filters out horror
6. **Over time**: Persona becomes more accurate, confidence improves
