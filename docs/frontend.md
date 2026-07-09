# CinePersona Frontend

React 19 + TypeScript + Vite cinematic AI movie companion UI.

## Tech Stack

| Layer | Choice |
|-------|--------|
| Framework | React 19 |
| Language | TypeScript 5.7 |
| Build | Vite 6 |
| Routing | React Router v7 |
| Server State | TanStack Query 5 |
| Client State | Zustand 5 |
| HTTP | Axios |
| Animations | Framer Motion |
| Icons | Lucide React |

## Directory Structure

```
frontend/
├── src/
│   ├── main.tsx              # Entry point: QueryClient + RouterProvider
│   ├── types/
│   │   ├── agent.ts          # RecommendResponse, ChatResponse, AgentUnderstanding
│   │   ├── movie.ts          # Movie, MovieDetail, MovieSearchResult
│   │   └── user.ts           # UserPersona, HistoryItem, FeedbackAction
│   ├── api/
│   │   ├── agent.api.ts      # POST /agent/recommend, POST /agent/chat
│   │   ├── movie.api.ts      # GET /movies/{id}, /search, /{id}/similar
│   │   ├── feedback.api.ts   # POST /feedback
│   │   └── user.api.ts       # GET /users/{id}/persona, /history, DELETE /memory
│   ├── lib/
│   │   ├── axios.ts          # Axios instance pointing to /api/v1
│   │   ├── axios.ts          # Axios base URL `/api/v1`, 60s timeout
│   │   └── tmdb-image.ts     # Image URL helpers (poster, backdrop)
│   ├── store/
│   │   ├── agent.store.ts    # Session state, thinking stages, recommendations
│   │   └── user.store.ts     # User ID (generated + localStorage)
│   ├── hooks/
│   │   ├── useRecommendations.ts  # useMutation for recommend + chat
│   │   └── usePersona.ts         # useQuery for persona + history
│   ├── app/
│   │   └── router.tsx        # Routes: /, /persona, /memory
│   ├── components/
│   │   ├── layout/
│   │   │   ├── Navbar.tsx     # Sticky nav with Agent, Persona, Memory links
│   │   │   └── AppLayout.tsx  # Navbar + Outlet
│   │   ├── agent/
│   │   │   ├── AgentInput.tsx      # Textarea + mood presets + submit
│   │   │   ├── AgentThinking.tsx   # Staged progress (5 steps)
│   │   │   └── AgentMessage.tsx    # Chat follow-up input
│   │   ├── movie/
│   │   │   ├── HeroMovie.tsx       # Large backdrop, #1 match, feedback buttons
│   │   │   ├── MovieCard.tsx       # Compact card for #2/#3
│   │   │   ├── MovieModal.tsx      # Detail modal with match breakdown
│   │   │   └── MatchBreakdown.tsx  # Semantic/Persona/Mood/Context bars
│   │   └── persona/
│   │       ├── PersonaHeader.tsx   # Avatar + name + description
│   │       ├── MoodChart.tsx      # Horizontal genre affinity bars
│   │       └── ThemeTags.tsx      # Clickable theme tag cloud
│   ├── pages/
│   │   ├── AgentPage.tsx     # Main agent interaction page
│   │   ├── PersonaPage.tsx   # User persona display
│   │   └── MemoryPage.tsx    # Session history timeline
│   └── styles/
│       └── index.css         # Dark cinematic theme
```

## Visual Theme

```
Background       #080808
Cards            #111111
Borders          #262626
Primary text     #FFFFFF
Secondary text   #A3A3A3
Accent           #D97706 (amber)
Error            #FCA5A5
```

## Routes

| Path | Page | Description |
|------|------|-------------|
| `/` | AgentPage | Main agent — describe mood, get recommendations |
| `/persona` | PersonaPage | View your generated movie persona |
| `/memory` | MemoryPage | Session history timeline |

## Component States

Each component handles:
- **Loading**: Skeleton/stage indicators during agent thinking
- **Empty**: Initial state with mood presets
- **Error**: "error" thinking stage with Try Again button
- **Success**: Recommendations with hero + cards + feedback buttons

## Agent Thinking Animation

The thinking screen shows 5 sequential stages:
1. Understanding your mood (800ms)
2. Reading your movie persona (600ms)
3. Searching 5,000 movies (1000ms)
4. Ranking matches (700ms)
5. Checking recommendation confidence (500ms)

Each stage shows a checkmark when complete, a spinner when active, and a dot when pending.

## Data Flow

```
User input
  -> useRecommendations mutation
    -> POST /api/v1/agent/recommend
    -> loading state triggers AgentThinking
    -> on success: update zustand store
    -> HeroMovie + MovieCard render
    -> user clicks Like/Dislike
      -> POST /api/v1/feedback
      -> persona updates on next query
    -> user types follow-up
      -> POST /api/v1/agent/chat
      -> new recommendations rendered
```

## User ID

Generated client-side on first visit:
```typescript
const id = `user_${Math.random().toString(36).substring(2, 10)}`;
localStorage.setItem("cinepersona_user_id", id);
```

Persisted in localStorage. Sent with every API request.

## Setup

```bash
cd frontend
npm install
npm run dev
```

## Vite Proxy

Requests to `/api/*` are proxied to `http://127.0.0.1:8000` via `vite.config.ts`, avoiding CORS in dev mode:

```ts
// vite.config.ts
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
      },
    },
  },
});
```

Override the API base URL with `VITE_API_URL` env var if needed.
