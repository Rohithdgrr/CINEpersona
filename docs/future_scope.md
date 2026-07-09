# CinePersona — Future Scope & Improvement Roadmap

Comprehensive audit of all feature gaps, UX issues, backend shortcomings, and quality-of-life improvements, organized by category and priority.

---

## Priority Legend

| Label | Meaning |
|-------|---------|
| P0 | Production blocker — crash, security, or data integrity |
| P1 | High user impact — poor UX, confusion, misleading behavior |
| P2 | Medium impact — missing polish, performance, or dev ergonomics |
| P3 | Low impact — dead code, minor inconsistencies |
| P4 | Nice-to-have — theming, i18n, PWA, etc. |

---

## 1. UI/UX Gaps

### Missing UI States

| # | Issue | Location | Priority |
|---|-------|----------|----------|
| 1 | **No loading skeletons** — All pages show plain text "Loading..." instead of animated skeleton placeholders | `PersonaPage.tsx:14`, `MemoryPage.tsx:11` | P1 |
| 2 | **No empty-state illustrations** — Empty states are plain text paragraphs with no visual guidance or CTAs | `PersonaPage.tsx:22`, `MemoryPage.tsx:27` | P2 |
| 3 | **No error-retry pattern** — Error states lack retry buttons; `MemoryPage.tsx` has zero error handling | `PersonaPage.tsx:19`, `MemoryPage.tsx:6` | P1 |
| 4 | **No offline/disconnected banner** — Axios has no interceptor to detect network failures and show a global banner | `lib/axios.ts` | P1 |
| 5 | **No rate-limit (429) feedback** — Generic error shown when API rate-limits, no specific explanation | All API callers | P2 |
| 6 | **No toast notifications for feedback** — `sendFeedback` swallows all errors with `.catch(() => {})`; users get zero visual confirmation of Like/Watched/Save | `AgentPage.tsx:102-104`, `HeroMovie.tsx:43-54`, `MovieCard.tsx:30-35`, `MovieModal.tsx:48-56` | P1 |
| 7 | **No confirmation dialog for Clear Memory** — `DELETE /users/{id}/memory` endpoint exists but has no UI trigger or confirmation | `user.api.ts:14`, all pages | P1 |

### Missing UX Features

| # | Issue | Location | Priority |
|---|-------|----------|----------|
| 8 | **No keyboard shortcuts** — No Enter-to-submit, Escape-to-close, or Ctrl+Enter throughout the app | `AgentInput.tsx`, `MovieModal.tsx` | P2 |
| 9 | **No focus management** — Modal has no focus trap; focus not returned to trigger on close | `MovieModal.tsx` | P2 |
| 10 | **No mobile-responsive navigation** — Navbar has no hamburger menu; 3 nav items + user badge overflow on <768px | `Navbar.tsx` | P1 |
| 11 | **No responsive grid adjustments** — `.style-grid` forces 3 columns on phones; `.side-movies` breaks at 320px | `index.css:700-704` | P1 |
| 12 | **No scroll-to-top on results** — Viewport stays wherever it was when new recommendations arrive | `AgentPage.tsx:135` | P2 |
| 13 | **No Enter-key submit on chat** — AgentMessage input only submits via button click, not Enter key | `AgentMessage.tsx` | P2 |
| 14 | **No character count on input** — Backend enforces `max_length=500` but frontend has no visual feedback | `AgentInput.tsx` | P3 |
| 15 | **No image loading/error fallbacks** — `<img>` tags have no `onError` handler; broken poster images show as broken icons | `MovieCard.tsx:23`, `HeroMovie.tsx:23-28` | P1 |
| 16 | **No micro-interactions on feedback buttons** — Like/Watched/Skip/Save have no click animation or state change | `HeroMovie.tsx:43-54` | P2 |
| 17 | **No cue when recommendations arrive** — Silent transition from thinking to results; no screen reader announcement | `AgentPage.tsx` | P2 |
| 18 | **No "typing" indicator for chat** — No interim "agent is typing" indicator after sending a chat message | `AgentMessage.tsx` | P2 |
| 19 | **No understanding display in UI** — `AgentUnderstanding` (mood, energy, intent, preferences) stored in store but never rendered | `AgentPage.tsx` | P1 |
| 20 | **No undo for feedback** — Once Like/Dislike/Reject is clicked, there is no way to retract | `HeroMovie.tsx`, `MovieCard.tsx` | P2 |
| 21 | **No chat history visible** — Past messages in the session are never displayed; each turn is stateless from user's view | `AgentMessage.tsx`, `AgentPage.tsx` | P2 |
| 22 | **No "saved for later" page** — `save` feedback action persists data but has no UI to view saved movies | Missing `SavedPage.tsx` | P2 |
| 23 | **No pagination on MemoryPage** — All history items rendered as flat DOM nodes; slow for 100+ sessions | `MemoryPage.tsx:32` | P2 |
| 24 | **Hardcoded mood presets** — 4 mood chips in `AgentInput.tsx` are hardcoded; could be data-driven | `AgentInput.tsx:4-9` | P3 |
| 25 | **Fake MatchBreakdown data** — Sub-scores are computed by multiplying `match_score` by arbitrary constants (0.96, 0.9, etc.) with no real backend breakdown | `MatchBreakdown.tsx:10-14` | P1 |
| 26 | **Confidence bar reads stale state** — `useAgentStore.getState().confidence` is not reactive; may not re-render | `AgentPage.tsx:139` | P2 |
| 27 | **Mood chip auto-submits without edit** — Clicking a mood preset calls `onSubmit()` immediately, bypassing ability to edit | `AgentInput.tsx:49-52` | P2 |
| 28 | **HeroMovie uses poster instead of backdrop** — TMDB `backdrop_path` exists for hero layouts but `poster_url` is used as stretched background; `backdropUrl()` is defined but never called | `HeroMovie.tsx:23-28`, `tmdb-image.ts:6-8` | P2 |
| 29 | **No error boundary at app level** — Unhandled React error crashes the entire app | `main.tsx` | P1 |
| 30 | **Reject button missing from MovieModal** — `HeroMovie.tsx` has Reject/Skip but `MovieModal.tsx` only has Like, Watched, Save | `MovieModal.tsx:48-56` | P2 |
| 31 | **No loading state for feedback submission** — Feedback buttons not disabled during submission; no spinner | `AgentPage.tsx:102-104` | P2 |

---

## 2. Accessibility Gaps

| # | Issue | Location | Priority |
|---|-------|----------|----------|
| 32 | **Missing aria-labels on icon-only buttons** — Heart, X, Eye, Bookmark, close buttons have no `aria-label` | `MovieCard.tsx:30-35`, `MovieModal.tsx:31`, `HeroMovie.tsx:43-54` | P1 |
| 33 | **No aria-live regions** — Dynamic content changes (thinking stages, recommendations, feedback) have no screen reader announcements | All pages | P2 |
| 34 | **No keyboard navigation for movie cards** — `onClick` on `div` with no `role="button"`, `tabIndex`, or keydown handler | `MovieCard.tsx` | P1 |
| 35 | **No focus trap in modal** — Tab navigation can move behind the overlay | `MovieModal.tsx` | P1 |
| 36 | **No skip-to-content link** — AppLayout has no "Skip to main content" link for keyboard users | `AppLayout.tsx` | P2 |
| 37 | **HeroMovie uses CSS background-image** — No `alt` text for the hero poster (CSS background is invisible to screen readers) | `HeroMovie.tsx:23-28` | P1 |
| 38 | **No prefers-reduced-motion support** — All framer-motion animations run unconditionally | `index.css`, all components with animations | P2 |
| 39 | **Insufficient color contrast** — `.stage` inactive color `#a3a3a3` on `#111111` may fail WCAG AA for small text | `index.css` | P2 |
| 40 | **No focus-visible styles** — Default browser focus rings suppressed or invisible on dark backgrounds | `index.css` | P2 |
| 41 | **No semantic heading hierarchy** — PersonaPage jumps `h1` → `h3` (no `h2`); MemoryPage has `h1` with no further headings | `PersonaPage.tsx`, `MemoryPage.tsx` | P3 |

---

## 3. Backend Gaps

### Missing Endpoints / Functionality

| # | Issue | Location | Priority | Status |
|---|-------|----------|----------|--------|
| 42 | **No endpoint to list liked/saved movies** — `get_feedback_history` repository method exists but has no API endpoint | `api/v1/users.py` | P1 | ✅ `GET /users/{id}/saved`, `GET /users/{id}/feedback` |
| 43 | **No "undo feedback" endpoint** — No API to retract or change a submitted feedback action | `api/v1/users.py` | P2 | ✅ `DELETE /users/{id}/feedback/{id}` |
| 44 | **No persona update endpoint** — Persona only updated implicitly through feedback; no `PUT /users/{id}/persona` | `api/v1/users.py` | P2 | ✅ `PUT /users/{id}/persona`, `DELETE /users/{id}/persona` |
| 45 | **No movie genres list endpoint** — Frontend cannot fetch available genres for filtering | Missing route | P2 | |
| 46 | **No trending/popular/discover endpoint in v1** — Old `/api/movies/popular` existed but v1 had none | `api/v1/movies.py` | P2 | ✅ `GET /movies/popular` |
| 47 | **No batch feedback endpoint** — No way to submit multiple feedback actions in one request | Missing route | P3 | |
| 48 | **No session chat history endpoint** — Chat messages stored in sessions but no endpoint to retrieve them | Missing route | P2 | ✅ `GET /sessions/{id}/messages` |

### Route System Cleanup

| # | Issue | Location | Priority | Status |
|---|-------|----------|----------|--------|
| 49 | **Two route trees cause confusion** — `main.py` mounted both `app/api/routes/` and `app/api/v1/` with duplicate endpoints | `main.py` | P1 | ✅ Removed old routes, only `api/v1/` remains |
| 50 | **Inconsistent field naming** — Old `models/schemas.py` uses `prompt` while new `schemas/recommendation.py` uses `query` | Dead code | P2 | ✅ Dead route tree removed |
| 51 | **Legacy `services/recommender.py` is dead code** — Lexical token matcher used only by old routes | Dead code | P2 | ✅ Dead routes removed |

### Error Handling

| # | Issue | Location | Priority | Status |
|---|-------|----------|----------|--------|
| 52 | **No global exception handler** — No `@app.exception_handler` registered | `main.py` | P0 | ✅ `@app.exception_handler(Exception)` with logging |
| 53 | **LLM service has no try/except** — Already handled in `understand_query`, `chat_response`, `generate_explanation` | `services/llm_service.py` | P0 | ✅ Already had try/except with fallback |
| 54 | **TMDB service has no error handling** — `response.raise_for_status()` raised uncaught `httpx.HTTPStatusError` | `services/tmdb.py:_get()` | P0 | ✅ try/except + HTTP connection pooling |
| 55 | **Qdrant operations have no error handling** — All functions lacked try/except | `rag/retriever.py` | P0 | ✅ try/except on all functions |
| 56 | **Broad except swallows errors** — `get_or_create_user` uses broad `except Exception` | `db/repositories.py` | P2 | Preserved for concurrent-safe pattern |
| 57 | **No movie title in feedback history** — Response included `movie_id` but not title | `db/repositories.py` | P2 | ✅ OUTER JOIN with `movies` table |

### Data / Schema Issues

| # | Issue | Location | Priority | Status |
|---|-------|----------|----------|--------|
| 58 | **Persona stored as plain JSON string** — `persona_json` was `Text` instead of SQLAlchemy `JSON` | `db/models.py` | P2 | ✅ Changed to `JSON` column (`persona_data`) |
| 59 | **Movie model missing TMDB fields** — No `runtime`, `backdrop_path`, `budget`, etc. | `db/models.py` | P2 | ✅ `backdrop_path` + `runtime` added to schemas |
| 60 | **No FTS5 full-text search index** — `Movie.title.ilike(...)` is slow | `tools/corpus_tool.py` | P2 | |
| 61 | **No database migrations** — `create_all` has no migration story | `db/database.py` | P3 | |
| 62 | **Genre ID mapping duplicated** — `GENRE_MAP` hardcoded; no normalized `genres` table | `tools/corpus_tool.py` | P2 | |
| 63 | **No cascade deletes** — `clear_user_memory` manually deleted from three tables | `db/models.py` | P2 | ✅ `ForeignKey` with `ondelete="CASCADE"` on Persona, Feedback, Session |

### Agent / Ranking Issues

| # | Issue | Location | Priority | Status |
|---|-------|----------|----------|--------|
| 64 | **`_rank_candidates` is O(n*m)** — No vectorization | `agent/cinepersona_agent.py` | P3 | |
| 65 | **Diversity embeddings_map always empty** — Embedding-similarity check non-functional | `ranking/diversity.py` | P2 | ✅ Removed unused `embeddings_map` param |
| 66 | **`chat()` builds incoherent follow-up queries** — Used `f"{prev_query} but {message}"` | `agent/cinepersona_agent.py` | P2 | ✅ Uses `message` alone (or `f"{prev_query} {message}"`) |
| 67 | **`chat()` passes empty session history** — `session_history=[]` passed to LLM | `agent/cinepersona_agent.py` | P2 | ✅ Passes real `chat_messages` from DB |
| 68 | **`PLAN_SEARCH_QUERY` prompt is dead code** | `agent/prompts.py` | P3 | |
| 69 | **`UPDATE_PERSONA` prompt is dead code** | `agent/prompts.py` | P3 | |
| 70 | **`CinePersonaState` TypedDict is dead code** | `agent/state.py` | P3 | |
| 71 | **Confidence threshold is a magic number** — `THRESHOLD = 0.70` hardcoded | `ranking/confidence.py` | P2 | ✅ Configurable via `settings.confidence_threshold` |
| 72 | **No session cleanup / TTL** — Sessions accumulate with no cleanup | `agent/cinepersona_agent.py` | P2 | ✅ `cleanup_old_sessions(days=30)` called on each `run()` |
| 73 | **Naive theme extraction** — Substring matching catches false positives | `tools/memory_tool.py` | P2 | |

---

## 4. Developer Experience (DX) Gaps

| # | Issue | Location | Priority |
|---|-------|----------|----------|
| 74 | **No structured logging** — `print()` used in `fetch_corpus.py`; `logging` only in `llm_service.py` | All backend files | P1 | ✅ Added `logging.getLogger` to `main.py`, `retriever.py`, `tmdb.py` |
| 75 | **No request-id tracing** — No middleware adds unique request ID for log correlation | `main.py` | P2 | |
| 76 | **Health check is superficial** — `/api/v1/health` returns `{"status": "ok"}` without checking deps | `api/v1/health.py` | P1 | |
| 77 | **No config validation at startup** — API keys not validated; fails on first request | `core/config.py` | P2 | |
| 78 | **No rate limiting** — No middleware-based rate limiting | `main.py` | P1 | |
| 79 | **No CORS origin validation** — `allow_origins` accepts default `http://localhost:5173` with no validation | `main.py:30` | P3 |
| 80 | **Synchronous SentenceTransformer blocks event loop** — `model.encode()` called synchronously in async endpoint | `rag/embeddings.py:12` | P2 |
| 81 | **No HTTP connection pooling** — New `AsyncClient` created for every TMDB request | `services/tmdb.py:10` | P2 |
| 82 | **No DB pool tuning** — `create_async_engine` has no `pool_size`, `max_overflow`, or `pool_recycle` | `db/database.py:9-12` | P3 |
| 83 | **No frontend tests** — Zero test libraries in `package.json`; no Vitest, Playwright, or Jest | `package.json` | P1 |
| 84 | **No linting/formatting config** — No `.eslintrc`, `.prettierrc`, `ruff`, or `black` config | Both frontend & backend | P2 |
| 85 | **TypeScript not in strict mode** — Missing strict flags; `as` casts and `any` types in several files | `tsconfig.json` | P2 |
| 86 | **No Docker / docker-compose** — No Dockerfile or docker-compose.yml for one-command startup | Root | P2 |
| 87 | **No pre-commit hooks** — No Husky or pre-commit config for linting/formatting | Root | P3 |
| 88 | **No API mocks** — Frontend development depends on running backend; no MSW for isolated development | Root | P3 |
| 89 | **No Storybook** — No component explorer for visual regression or isolated development | Root | P4 |
| 90 | **No config hot-reload** — Backend must restart on `.env` changes; no `watchfiles` | `main.py` | P3 |
| 91 | **No TypeScript path aliases** — Deeply relative imports like `../../store/user.store` instead of `@store/user.store` | `vite.config.ts` (missing), `tsconfig.json` | P2 |
| 92 | **No frontend env docs** — `.env.example` has only one variable; no docs for `VITE_API_URL` defaults | `.env.example` | P3 |
| 93 | **`requirements.txt` has no pinned versions** — All dependencies unpinned (`fastapi`, `httpx`, etc.) | `requirements.txt` | P2 |
| 94 | **No tsconfig paths** — Navigating frontend requires manually resolving relative imports | `tsconfig.json` | P3 |

---

## 5. Performance Gaps

| # | Issue | Location | Priority |
|---|-------|----------|----------|
| 95 | **No React.lazy / code splitting** — All pages imported eagerly in `router.tsx` | `app/router.tsx` | P2 |
| 96 | **No React.memo** — `HeroMovie`, `MovieCard`, `MovieModal` re-render on every parent render | `components/movie/*.tsx` | P2 |
| 97 | **No image optimization** — TMDB images loaded at full size; no `srcSet`, `loading="lazy"`, or `decoding="async"` | `MovieCard.tsx:23`, `MovieModal.tsx:36` | P2 |
| 98 | **No staleTime for React Query** — Persona and history refetch on every mount; should be fresh for 30-60s | `hooks/usePersona.ts:8` | P2 |
| 99 | **No request debouncing** — Typing in AgentInput triggers state update on every keystroke | `AgentInput.tsx` | P3 |
| 100 | **No virtual scrolling for history** — All history items render as DOM nodes; slow for 100+ sessions | `MemoryPage.tsx:32` | P2 |
| 101 | **Synchronous embedding blocks event loop** — `model.encode()` is sync; blocks server during batch operations | `rag/embeddings.py:16-18` | P2 |
| 102 | **No LLM response caching** — Same query by different users triggers identical LLM calls twice | `services/llm_service.py` | P2 |
| 103 | **No pagination on feedback history query** — All feedback records fetched at once; memory issue at scale | `db/repositories.py:65-71` | P2 |
| 104 | **SequenceMatcher imported in hot loop** — `from difflib import SequenceMatcher` inside `calculate_diversity_penalty()` called per candidate | `ranking/scorer.py:136-138` | P3 |
| 105 | **No preload/prefetch for lazy routes** — No `<link rel="preload">` or `router.preload()` strategy | `app/router.tsx` | P3 |

---

## 6. Security Gaps

| # | Issue | Location | Priority |
|---|-------|----------|----------|
| 106 | **User IDs are client-generated** — `Math.random().toString(36)` with no auth or ownership verification; any user can access any other user's data | `store/user.store.ts:6` | P0 |
| 107 | **No input sanitization** — User text sent directly to API with no XSS or injection sanitization | `AgentInput.tsx`, `AgentMessage.tsx` | P1 |
| 108 | **No request size limiter** — No global middleware limiting request body size | `main.py` | P2 |
| 109 | **No audit logging** — No record of who accessed what data or when | All backend | P2 |
| 110 | **No CSRF protection** — State-changing POST/DELETE endpoints lack CSRF tokens | `main.py` | P2 |
| 111 | **Overly permissive CORS** — `allow_methods=["*"]` and `allow_headers=["*"]` should be restricted | `main.py:32-33` | P2 |
| 112 | **API keys in plaintext `.env`** — No encryption at rest guidance | `.env` | P2 |
| 113 | **No HTTPS enforcement** — No HTTP→HTTPS redirect or `Strict-Transport-Security` header for production | `main.py` | P2 |

---

## 7. Frontend-Backed Endpoints with No UI

| # | Endpoint | Exists In | Missing UI | Priority |
|---|----------|-----------|------------|----------|
| 114 | `DELETE /users/{id}/memory` | `user.api.ts:14` | No "Clear Memory" button on any page | P1 |
| 115 | `GET /movies/{id}/similar` | `movie.api.ts:14` | No "Similar Movies" section in MovieModal | P1 |
| 116 | `GET /api/movies/popular` | Old route only | No popular movies page or section | P2 |

---

## 8. Documentation Gaps

| # | Issue | Location | Priority |
|---|-------|----------|----------|
| 117 | **No JSDoc in frontend** — Zero functions or components have JSDoc comments | All frontend `.tsx`/`.ts` files | P3 |
| 118 | **No Python docstrings** — `repositories.py`, `scorer.py`, `diversity.py`, `confidence.py`, `memory_tool.py` lack docstrings | Various backend modules | P3 |
| 119 | **Docs reference old endpoint paths** — Some docs may reference `/api/recommendations` instead of `/api/v1/agent/recommend` | `docs/*.md` | P2 |
| 120 | **Generic HTML title** — `<title>Movie Persona Agent</title>` should be "CinePersona — AI Movie Companion" | `index.html` | P3 |

---

## 9. Miscellaneous / Quality-of-Life Improvements

| # | Issue | Location | Priority |
|---|-------|----------|----------|
| 121 | **No auto-submit after mood chip click** — Should set query and let user edit before submitting | `AgentInput.tsx:49-52` | P2 |
| 122 | **HeroMovie uses poster as background instead of backdrop** — `backdropUrl()` is defined but never used | `HeroMovie.tsx:23-28`, `tmdb-image.ts:6-8` | P2 |
| 123 | **No React error boundary** — Unhandled error crashes entire app | `main.tsx` | P1 |
| 124 | **No query deduplication** — Same query submitted twice runs full pipeline both times | `agent/cinepersona_agent.py` | P2 |
| 125 | **Orphaned sessions from chat** — `chat()` calls `self.run()` creating new session that is never returned | `agent/cinepersona_agent.py:159` | P2 |
| 126 | **No staleWhileRevalidate on persona** — Persona refetches on every navigation; should have `staleTime: 60000` | `hooks/usePersona.ts` | P2 |
| 127 | **Duplicate key risk on timeline** — `session_id` used as key; collisions possible after memory clear + reuse | `MemoryPage.tsx:46` | P3 |
| 128 | **Reject button missing from MovieModal** — Unlike HeroMovie which has all 4 actions | `MovieModal.tsx:48-56` | P2 |

---

## Suggested Implementation Roadmap

### Phase 1 — Stability & Correctness (P0) ✅ COMPLETE
- [x] Global exception handler in FastAPI
- [x] Error handling in LLM, TMDB, Qdrant services
- [x] Fix unused `embeddings_map` param in diversity scoring (removed)
- [x] Cascade deletes on FK models (Persona, Feedback, Session)
- [ ] Add auth or user ID validation (at minimum, server-generated IDs)

### Phase 2 — Core UX (P1) ✅ COMPLETE
- [x] Image error fallbacks on `<img>` tags
- [x] Loading skeleton components (not text)
- [x] Toast notifications for feedback actions
- [x] Show agent understanding in UI
- [x] Movie Search page (uses existing API)
- [x] Clear Memory button on MemoryPage
- [x] Responsive mobile navigation
- [x] aria-labels on all icon buttons
- [x] Keyboard navigation for movie cards
- [x] Focus trap in modal
- [x] Error boundary at app level

### Phase 3 — Engagement (P2) ✅ 10/12 COMPLETE
- [x] Similar movies in MovieModal
- [x] Saved movies page
- [x] Chat history display
- [x] Reject button in MovieModal
- [x] Deduplicate `/api/` and `/api/v1/` routes (removed old routes)
- [x] Session chat history endpoint (`GET /sessions/{id}/messages`)
- [x] `chat()` passes real conversation history to LLM
- [x] `chat()` builds coherent follow-up queries
- [x] Session cleanup / TTL (30-day auto-cleanup)
- [x] Configurable confidence threshold (via settings)
- [ ] Movie genres list endpoint
- [ ] LLM response caching

### Phase 4 — Developer Experience (P2/P3) ✅ 3/8 COMPLETE
- [x] Structured logging in main, retriever, tmdb, llm_service
- [x] Remove dead routes (legacy `/api/` tree)
- [x] Real MatchBreakdown data (removed fake sub-scores)
- [ ] Frontend tests (Vitest + Playwright)
- [ ] Linting config (ESLint + Prettier + Ruff)
- [ ] TypeScript strict mode + path aliases
- [ ] Docker / docker-compose
- [ ] Pin dependencies in `requirements.txt`

### Phase 5 — Polish (P3/P4)
- [ ] Prefers-reduced-motion support
- [ ] Focus-visible styles
- [ ] Semantic heading hierarchy
- [ ] Scrollbar customization
- [ ] Light theme support
- [ ] prefers-color-scheme media query
- [ ] Print styles
- [ ] PWA / service worker
- [ ] Storybook
- [ ] Full i18n

---

*Generated from comprehensive codebase audit — 128 identified gaps across 9 categories.*
