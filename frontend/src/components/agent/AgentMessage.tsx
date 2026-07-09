import { useState, useEffect, useRef } from "react";
import { Send } from "lucide-react";
import { useAgentStore } from "../../store/agent.store";

interface Props {
  onSubmit: (message: string) => void;
  disabled: boolean;
}

export default function AgentMessage({ onSubmit, disabled }: Props) {
  const [message, setMessage] = useState("");
  const chatHistory = useAgentStore((s) => s.chatHistory);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [chatHistory.length]);

  function send() {
    if (message.trim()) {
      onSubmit(message.trim());
      setMessage("");
    }
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    send();
  }

  function handleKey(e: React.KeyboardEvent) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      send();
    }
  }

  return (
    <div className="agent-message">
      {chatHistory.length > 0 && (
        <div className="chat-history">
          {chatHistory.map((msg, i) => (
            <div key={i} className={`chat-bubble chat-${msg.role}`}>
              {msg.text}
            </div>
          ))}
          <div ref={bottomRef} />
        </div>
      )}
      <p className="refine-prompt">Not feeling these? Tell me more...</p>
        <form onSubmit={handleSubmit}>
        <label htmlFor="agent-chat-input" className="visually-hidden">Refine your request</label>
        <input
          id="agent-chat-input"
          type="text"
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          onKeyDown={handleKey}
          placeholder="Something faster and less emotional..."
          disabled={disabled}
        />
        <button type="submit" disabled={disabled || !message.trim()}>
          <Send size={16} /> Ask CinePersona
        </button>
      </form>
    </div>
  );
}
