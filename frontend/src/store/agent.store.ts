import { create } from "zustand";
import type { AgentUnderstanding, MovieRecommendation } from "../types/agent";

export type ThinkingStage =
  | "idle"
  | "understanding"
  | "memory"
  | "searching"
  | "ranking"
  | "confidence"
  | "done"
  | "error";

export interface ChatMessage {
  role: "user" | "agent";
  text: string;
}

interface AgentState {
  sessionId: string | null;
  understanding: AgentUnderstanding | null;
  recommendations: MovieRecommendation[];
  confidence: number;
  thinkingStage: ThinkingStage;
  isThinking: boolean;
  chatHistory: ChatMessage[];
  setSessionId: (id: string) => void;
  setUnderstanding: (u: AgentUnderstanding) => void;
  setRecommendations: (r: MovieRecommendation[]) => void;
  setConfidence: (c: number) => void;
  setThinkingStage: (s: ThinkingStage) => void;
  setIsThinking: (v: boolean) => void;
  addChatMessage: (msg: ChatMessage) => void;
  reset: () => void;
}

export const useAgentStore = create<AgentState>((set) => ({
  sessionId: null,
  understanding: null,
  recommendations: [],
  confidence: 0,
  thinkingStage: "idle",
  isThinking: false,
  chatHistory: [],
  setSessionId: (id) => set({ sessionId: id }),
  setUnderstanding: (u) => set({ understanding: u }),
  setRecommendations: (r) => set({ recommendations: r }),
  setConfidence: (c) => set({ confidence: c }),
  setThinkingStage: (s) => set({ thinkingStage: s }),
  setIsThinking: (v) => set({ isThinking: v }),
  addChatMessage: (msg) => set((s) => ({ chatHistory: [...s.chatHistory, msg] })),
  reset: () =>
    set({
      sessionId: null,
      understanding: null,
      recommendations: [],
      confidence: 0,
      thinkingStage: "idle",
      isThinking: false,
      chatHistory: [],
    }),
}));
