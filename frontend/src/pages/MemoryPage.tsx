import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { useUserStore } from "../store/user.store";
import { useHistory } from "../hooks/usePersona";
import { clearMemory } from "../api/user.api";
import Skeleton from "../components/ui/Skeleton";
import ConfirmDialog from "../components/ui/ConfirmDialog";

export default function MemoryPage() {
  const userId = useUserStore((s) => s.userId);
  const { data: historyData, isLoading, error, refetch } = useHistory(userId);
  const [clearing, setClearing] = useState(false);
  const [showConfirm, setShowConfirm] = useState(false);

  const clearMutation = useMutation({
    mutationFn: () => clearMemory(userId),
    onSuccess: () => {
      refetch();
      setClearing(false);
    },
    onError: () => setClearing(false),
  });

  function handleClear() {
    setClearing(true);
    clearMutation.mutate();
    setShowConfirm(false);
  }

  if (isLoading) {
    return (
      <div className="memory-page">
        <Skeleton width="250px" height="32px" />
        <Skeleton width="400px" height="14px" />
        <div className="timeline" style={{ marginTop: 32 }}>
          {[1, 2, 3].map((i) => (
            <div key={i} className="timeline-item">
              <div className="timeline-dot" />
              <div className="timeline-content">
                <Skeleton width="120px" height="12px" />
                <Skeleton width="280px" height="18px" />
                <Skeleton width="180px" height="14px" />
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="memory-page">
        <div className="error-card">
          <p>Could not load memory.</p>
          <button className="btn-primary" onClick={() => refetch()}>Try Again</button>
        </div>
      </div>
    );
  }

  const items = historyData?.history || [];

  return (
    <div className="memory-page">
      <div className="memory-header">
        <div>
          <h1>CinePersona Memory</h1>
          <p className="subtitle">
            Your agent remembers your preferences and refines recommendations over time.
          </p>
        </div>
        {items.length > 0 && (
          <button
            className="btn-danger"
            onClick={() => setShowConfirm(true)}
            disabled={clearing}
          >
            {clearing ? "Clearing..." : "Clear Memory"}
          </button>
        )}
      </div>

      {items.length === 0 && (
        <div className="empty-state-card">
          <div className="empty-icon">🎬</div>
          <p>No memory yet. Start getting recommendations to build your persona.</p>
          <a href="/" className="btn-primary" style={{ display: "inline-block", marginTop: 16 }}>Get Recommendations</a>
        </div>
      )}

      <div className="timeline">
        {items.map((item) => {
          const date = item.created_at
            ? new Date(item.created_at).toLocaleDateString("en-US", {
                month: "short",
                day: "numeric",
                hour: "2-digit",
                minute: "2-digit",
              })
            : "";
          const u = item.understanding;
          const moods = typeof u?.mood === "string" ? u.mood : "";
          const prefs = Array.isArray(u?.positive_preferences) ? u.positive_preferences.map(String) : [];

          return (
            <div key={item.session_id} className="timeline-item">
              <div className="timeline-dot" />
              <div className="timeline-content">
                <span className="timeline-date">{date}</span>
                <p className="timeline-query">"{item.query}"</p>
                {moods && <span className="timeline-mood">{moods}</span>}
                {prefs.length > 0 && (
                  <div className="timeline-tags">
                    {prefs.map((p: string) => (
                      <span key={p} className="tag">{p}</span>
                    ))}
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>

      <ConfirmDialog
        open={showConfirm}
        title="Clear Memory"
        message="Clear all memory and reset your persona?"
        confirmLabel="Clear"
        onConfirm={handleClear}
        onCancel={() => setShowConfirm(false)}
      />
    </div>
  );
}
export { MemoryPage as Component };
