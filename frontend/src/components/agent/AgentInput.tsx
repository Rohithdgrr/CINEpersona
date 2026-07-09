import { type FormEvent, useState } from "react";
import { Sparkles } from "lucide-react";

const MOOD_PRESETS = [
  { label: "Late Night", icon: "🌙", query: "Something calm and easy for late night" },
  { label: "Mind-Bending", icon: "🧠", query: "I want a thought-provoking mind-bending movie" },
  { label: "Comfort", icon: "❤️", query: "I want something heartwarming and comforting" },
  { label: "Thrilling", icon: "⚡", query: "I want an exciting thrilling movie" },
];

interface Props {
  onSubmit: (query: string) => void;
  disabled: boolean;
}

export default function AgentInput({ onSubmit, disabled }: Props) {
  const [query, setQuery] = useState("");

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (query.trim()) onSubmit(query.trim());
  }

  return (
    <section className="agent-input">
      <p className="eyebrow">CINEPERSONA AGENT</p>
      <h1>What do you feel like watching?</h1>
      <p className="subtitle">
        Describe your mood, who you're with, or the vibe you want.
      </p>
      <form onSubmit={handleSubmit}>
        <div className="textarea-wrap">
          <label htmlFor="agent-query" className="sr-only">Describe what you want to watch</label>
          <textarea
            id="agent-query"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="I'm tired and alone. I want emotional sci-fi but nothing depressing..."
            disabled={disabled}
            rows={4}
            maxLength={500}
            aria-describedby="char-count"
          />
          <span id="char-count" className="char-count">{query.length}/500</span>
        </div>
        <button type="submit" disabled={disabled || !query.trim()} className="btn-primary">
          <Sparkles size={18} />
          {disabled ? "Thinking..." : "Find My Movie"}
        </button>
      </form>
      <div className="mood-presets">
        {MOOD_PRESETS.map((preset) => (
          <button
            key={preset.label}
            className="mood-chip"
            onClick={() => setQuery(preset.query)}
            disabled={disabled}
          >
            {preset.icon} {preset.label}
          </button>
        ))}
      </div>
    </section>
  );
}
