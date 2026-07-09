import api from "../lib/axios";
import type { FeedbackAction } from "../types/user";

export async function sendFeedback(
  userId: string,
  movieId: number,
  action: FeedbackAction,
): Promise<{ success: boolean; message: string }> {
  const { data } = await api.post("/feedback", {
    user_id: userId,
    movie_id: movieId,
    action,
  });
  return data;
}
