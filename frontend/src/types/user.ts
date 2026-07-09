export interface UserPersona {
  user_id: string;
  persona: {
    name: string;
    description: string;
    favorite_moods: string[];
    favorite_themes: string[];
    preferred_pace: string;
    darkness_tolerance: number;
    complexity_preference: number;
    genre_affinities: Record<string, number>;
  };
}

export interface HistoryItem {
  session_id: string;
  query: string;
  understanding: Record<string, unknown>;
  recommended_movie_ids: number[];
  created_at: string | null;
}

export interface UserHistory {
  user_id: string;
  history: HistoryItem[];
}

export type FeedbackAction = "like" | "dislike" | "watched" | "reject" | "save";
