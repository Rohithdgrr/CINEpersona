import { motion } from "framer-motion";
import { Check, Loader } from "lucide-react";
import type { ThinkingStage } from "../../store/agent.store";

const STAGES: { key: ThinkingStage; label: string }[] = [
  { key: "understanding", label: "Understanding your mood" },
  { key: "memory", label: "Reading your movie persona" },
  { key: "searching", label: "Searching 5,000 movies" },
  { key: "ranking", label: "Ranking matches" },
  { key: "confidence", label: "Checking recommendation confidence" },
];

interface Props {
  currentStage: ThinkingStage;
}

export default function AgentThinking({ currentStage }: Props) {
  const currentIdx = STAGES.findIndex((s) => s.key === currentStage);

  return (
    <div className="agent-thinking">
      <div className="thinking-pulse">
        <motion.div
          animate={{ scale: [1, 1.2, 1] }}
          transition={{ repeat: Infinity, duration: 1.5 }}
          className="thinking-dot"
        />
      </div>
      <h2 id="thinking-label">CinePersona is thinking</h2>
      <div className="stages" role="list" aria-labelledby="thinking-label">
        {STAGES.map((stage, i) => {
          const isDone = i < currentIdx;
          const isCurrent = i === currentIdx;
          return (
            <div key={stage.key} className={`stage ${isDone ? "done" : ""} ${isCurrent ? "active" : ""}`} role="listitem" aria-label={`${stage.label}${isDone ? " — done" : isCurrent ? " — in progress" : ""}`}>
              <span className="stage-icon" aria-hidden="true">
                {isDone ? <Check size={16} /> : isCurrent ? <Loader size={16} className="spin" /> : <span className="dot" />}
              </span>
              <span className="stage-label">{stage.label}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
