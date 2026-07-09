import api from "../lib/axios";
import type { RecommendResponse, ChatResponse } from "../types/agent";

export async function recommendMovies(
  userId: string,
  query: string,
  limit = 3,
): Promise<RecommendResponse> {
  const { data } = await api.post("/agent/recommend", {
    user_id: userId,
    query,
    limit,
  });
  return data;
}

export async function chatWithAgent(
  userId: string,
  sessionId: string,
  message: string,
): Promise<ChatResponse> {
  const { data } = await api.post("/agent/chat", {
    user_id: userId,
    session_id: sessionId,
    message,
  });
  return data;
}
