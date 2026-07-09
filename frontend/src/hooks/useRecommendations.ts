import { useMutation } from "@tanstack/react-query";
import { recommendMovies, chatWithAgent } from "../api/agent.api";

export function useRecommendMovies() {
  return useMutation({
    mutationFn: ({ userId, query }: { userId: string; query: string }) =>
      recommendMovies(userId, query),
  });
}

export function useChatWithAgent() {
  return useMutation({
    mutationFn: ({
      userId,
      sessionId,
      message,
    }: {
      userId: string;
      sessionId: string;
      message: string;
    }) => chatWithAgent(userId, sessionId, message),
  });
}
