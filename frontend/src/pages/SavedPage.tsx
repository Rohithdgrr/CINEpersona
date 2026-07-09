import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useUserStore } from "../store/user.store";
import { getSavedMovies } from "../api/user.api";
import { useToastStore } from "../store/toast.store";
import api from "../lib/axios";
import Skeleton from "../components/ui/Skeleton";

export default function SavedPage() {
  const userId = useUserStore((s) => s.userId);
  const queryClient = useQueryClient();
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["saved", userId],
    queryFn: () => getSavedMovies(userId),
    enabled: !!userId,
    staleTime: 30_000,
  });

  const unsaveMutation = useMutation({
    mutationFn: async (feedbackId: number) => {
      await api.delete(`/users/${userId}/feedback/${feedbackId}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["saved", userId] });
      useToastStore.getState().add("Removed from saved");
    },
    onError: () => {
      useToastStore.getState().add("Could not unsave", "error");
    },
  });

  if (isLoading) {
    return (
      <div className="persona-page">
        <Skeleton width="160px" height="32px" />
        <Skeleton width="280px" height="14px" />
        <div className="side-movies" style={{ marginTop: 24 }}>
          {[1, 2, 3].map((i) => (
            <div key={i} className="movie-card" style={{ padding: 0 }}>
              <Skeleton width="100%" height="300px" variant="rect" />
            </div>
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="persona-page">
        <div className="error-card">
          <p>Could not load saved movies.</p>
          <button className="btn-primary" onClick={() => refetch()}>Try Again</button>
        </div>
      </div>
    );
  }

  const items = data?.saved || [];

  return (
    <div className="persona-page">
      <h1>Saved for Later</h1>
      <p className="subtitle">Movies you've bookmarked</p>

      {items.length === 0 && (
        <div className="empty-state-card">
          <div className="empty-icon">🔖</div>
          <p>No saved movies yet. Click the Save button on any recommendation.</p>
          <a href="/" className="btn-primary" style={{ display: "inline-block", marginTop: 16 }}>Get Recommendations</a>
        </div>
      )}

      <div className="side-movies" style={{ marginTop: 24 }}>
        {items.map((m) => (
          <div key={m.movie_id} className="movie-card" style={{ cursor: "default" }}>
            <div className="card-poster">
              {m.poster_url && (
                <img
                  src={m.poster_url}
                  alt={m.title}
                  onError={(e) => { (e.target as HTMLImageElement).src = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='300' height='450' fill='%23111'%3E%3Crect width='300' height='450'/%3E%3Ctext x='150' y='225' text-anchor='middle' fill='%23555' font-size='48'%3E🎬%3C/text%3E%3C/svg%3E"; }}
                />
              )}
            </div>
            <div className="card-body">
              <h3>{m.title}</h3>
              <p className="card-reason">{m.overview?.slice(0, 120)}...</p>
              <button
                className="btn-icon btn-unsave"
                onClick={() => m.feedback_id && unsaveMutation.mutate(m.feedback_id)}
                disabled={unsaveMutation.isPending}
                aria-label={`Remove ${m.title} from saved`}
              >
                {unsaveMutation.isPending ? "Removing..." : "Unsave"}
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
export { SavedPage as Component };
