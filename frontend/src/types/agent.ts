export interface AgentUnderstanding {
  mood: string;
  energy: string;
  intent: string;
  genres: string[];
  positive_preferences: string[];
  negative_preferences: string[];
}

export interface MovieRecommendation {
  movie_id: number;
  title: string;
  match_score: number;
  reason: string;
  poster_url: string;
  backdrop_url?: string;
  overview: string;
  warnings: string[];
}

export interface RecommendResponse {
  session_id: string;
  understanding: AgentUnderstanding;
  confidence: number;
  recommendations: MovieRecommendation[];
}

export interface ChatResponse {
  session_id: string;
  message: string;
  recommendations: MovieRecommendation[];
}

export interface RecommendRequest {
  user_id: string;
  query: string;
  limit?: number;
}

export interface ChatRequest {
  user_id: string;
  session_id: string;
  message: string;
}
