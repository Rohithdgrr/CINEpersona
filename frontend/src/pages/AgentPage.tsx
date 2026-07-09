import { useState, useEffect, useRef, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useMutation } from "@tanstack/react-query";
import { recommendMovies, chatWithAgent } from "../api/agent.api";
import { sendFeedback } from "../api/feedback.api";
import { useToastStore } from "../store/toast.store";
import { useUserStore } from "../store/user.store";
import { useAgentStore } from "../store/agent.store";
import type { ThinkingStage, ChatMessage } from "../store/agent.store";
import type { FeedbackAction } from "../types/user";
import type { MovieRecommendation } from "../types/agent";
import AgentInput from "../components/agent/AgentInput";
import AgentThinking from "../components/agent/AgentThinking";
import AgentMessage from "../components/agent/AgentMessage";
import HeroMovie from "../components/movie/HeroMovie";
import MovieCard from "../components/movie/MovieCard";
import MovieModal from "../components/movie/MovieModal";

const THINKING_DELAYS: { stage: ThinkingStage; delay: number }[] = [
  { stage: "understanding", delay: 800 },
  { stage: "memory", delay: 600 },
  { stage: "searching", delay: 1000 },
  { stage: "ranking", delay: 700 },
  { stage: "confidence", delay: 500 },
];

export default function AgentPage() {
  const userId = useUserStore((s) => s.userId);
  const {
    sessionId,
    understanding,
    recommendations,
    confidence,
    thinkingStage,
    isThinking,
    setSessionId,
    setRecommendations,
    setConfidence,
    setUnderstanding,
    setThinkingStage,
    setIsThinking,
    addChatMessage,
    reset,
  } = useAgentStore();

  const [selectedMovie, setSelectedMovie] = useState<MovieRecommendation | null>(null);
  const stagesRef = useRef<ReturnType<typeof setTimeout>[]>([]);
  const heroRef = useRef<HTMLDivElement>(null);

  const recommendMutation = useMutation({
    mutationFn: ({ query }: { query: string }) => recommendMovies(userId, query),
    onSuccess: (data, vars) => {
      setSessionId(data.session_id);
      setUnderstanding(data.understanding);
      setRecommendations(data.recommendations);
      setConfidence(data.confidence);
      setThinkingStage("done");
      setIsThinking(false);
      addChatMessage({ role: "user", text: vars.query });
    },
    onError: () => {
      setIsThinking(false);
      setThinkingStage("error");
    },
  });

  const chatMutation = useMutation({
    mutationFn: (message: string) => {
      if (!sessionId) throw new Error("No active session");
      return chatWithAgent(userId, sessionId, message);
    },
    onSuccess: (data, msg) => {
      setSessionId(data.session_id);
      addChatMessage({ role: "user", text: msg });
      if (data.message) {
        addChatMessage({ role: "agent", text: data.message });
      }
      if (data.recommendations.length > 0) {
        setRecommendations(data.recommendations);
      }
      setIsThinking(false);
      setThinkingStage("done");
    },
    onError: () => {
      setIsThinking(false);
      setThinkingStage("error");
    },
  });

  function animateThinking() {
    setIsThinking(true);
    stagesRef.current.forEach(clearTimeout);
    stagesRef.current = [];

    THINKING_DELAYS.forEach(({ stage, delay }, i) => {
      const cumulative = THINKING_DELAYS.slice(0, i + 1).reduce((sum, s) => sum + s.delay, 0);
      const t = setTimeout(() => setThinkingStage(stage), cumulative - delay);
      stagesRef.current.push(t);
    });
  }

  function handleSubmit(query: string) {
    reset();
    animateThinking();
    recommendMutation.mutate({ query });
  }

  function handleChat(message: string) {
    if (!sessionId) return;
    animateThinking();
    chatMutation.mutate(message);
  }

  const handleFeedback = useCallback((movieId: number, action: FeedbackAction) => {
    sendFeedback(userId, movieId, action)
      .then(() => useToastStore.getState().add(`${action} saved!`))
      .catch(() => useToastStore.getState().add("Failed to save feedback", "error"));
  }, [userId]);

  useEffect(() => {
    return () => stagesRef.current.forEach(clearTimeout);
  }, []);

  useEffect(() => {
    if (recommendations.length > 0 && heroRef.current) {
      heroRef.current.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }, [recommendations]);

  return (
    <div className="agent-page">
      <div aria-live="polite" className="sr-only">
        {isThinking && `Searching: ${thinkingStage}`}
        {!isThinking && recommendations.length > 0 && `${recommendations.length} recommendations ready`}
      </div>

      {!recommendations.length && !isThinking && (
        <AgentInput onSubmit={handleSubmit} disabled={recommendMutation.isPending} />
      )}

      <AnimatePresence>
        {isThinking && thinkingStage !== "done" && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
          >
            <AgentThinking currentStage={thinkingStage} />
          </motion.div>
        )}
      </AnimatePresence>

      {thinkingStage === "error" && (
        <div className="error-card">
          <p>Could not reach the movie agent. Try again.</p>
          <button className="btn-primary" onClick={() => setThinkingStage("idle")}>Try Again</button>
        </div>
      )}

      {recommendations.length > 0 && (
        <>
          <div ref={heroRef}>
            <HeroMovie movie={recommendations[0]} onFeedback={handleFeedback} />
          </div>
          {understanding && (
            <div className="understanding-card">
              <span className="chip">{understanding.mood}</span>
              <span className="chip">{understanding.energy}</span>
              <span className="chip">{understanding.intent}</span>
              {understanding.positive_preferences.map((p) => <span key={p} className="chip positive">{p}</span>)}
              {understanding.negative_preferences.map((p) => <span key={p} className="chip negative">{p}</span>)}
            </div>
          )}
          <div className="confidence-bar">
            Confidence: {confidence.toFixed(2)}
          </div>

          {recommendations.length > 1 && (
            <section className="also-for-you">
              <h3>Also for you</h3>
              <div className="side-movies">
                {recommendations.slice(1).map((movie, i) => (
                  <MovieCard
                    key={movie.movie_id}
                    movie={movie}
                    index={i}
                    onFeedback={handleFeedback}
                    onClick={() => setSelectedMovie(movie)}
                  />
                ))}
              </div>
            </section>
          )}

          <AgentMessage onSubmit={handleChat} disabled={chatMutation.isPending} />
        </>
      )}

      <MovieModal
        movie={selectedMovie}
        onClose={() => setSelectedMovie(null)}
        onFeedback={handleFeedback}
      />
    </div>
  );
}
export { AgentPage as Component };
