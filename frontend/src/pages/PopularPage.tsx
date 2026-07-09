import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { getPopularMovies } from "../api/movie.api";
import { imageUrl } from "../lib/tmdb-image";
import Skeleton from "../components/ui/Skeleton";

export default function PopularPage() {
  const [page, setPage] = useState(1);
  const { data: movies, isLoading, error, refetch, isFetching } = useQuery({
    queryKey: ["popular", page],
    queryFn: () => getPopularMovies(page),
    staleTime: 120_000,
    placeholderData: (prev) => prev,
  });

  if (isLoading) {
    return (
      <div className="persona-page">
        <Skeleton width="200px" height="32px" />
        <div className="side-movies" style={{ marginTop: 24 }}>
          {[1, 2, 3, 4].map((i) => (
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
          <p>Could not load popular movies.</p>
          <button className="btn-primary" onClick={() => refetch()}>Try Again</button>
        </div>
      </div>
    );
  }

  return (
    <div className="persona-page">
      <h1>Popular Movies</h1>
      <p className="subtitle">Trending movies from TMDB</p>
      <div className="side-movies" style={{ marginTop: 24 }}>
        {(movies || []).map((m) => (
          <div key={m.id} className="movie-card" style={{ cursor: "default" }}>
            <div className="card-poster">
              {m.poster_path && (
                <img
                  src={imageUrl(m.poster_path, "w342")}
                  alt={m.title}
                  loading="lazy"
                  onError={(e) => { (e.target as HTMLImageElement).src = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='300' height='450' fill='%23111'%3E%3Crect width='300' height='450'/%3E%3Ctext x='150' y='225' text-anchor='middle' fill='%23555' font-size='48'%3E🎬%3C/text%3E%3C/svg%3E"; }}
                />
              )}
              <div className="card-score">{m.vote_average.toFixed(1)}</div>
            </div>
            <div className="card-body">
              <h3>{m.title}</h3>
              <p className="card-reason">{m.release_date?.slice(0, 4) || ""}</p>
            </div>
          </div>
        ))}
      </div>
      <div className="pagination" style={{ display: "flex", justifyContent: "center", gap: 12, marginTop: 24 }}>
        <button className="btn-primary" onClick={() => setPage((p) => Math.max(1, p - 1))} disabled={page === 1 || isFetching}>
          Previous
        </button>
        <span style={{ alignSelf: "center", color: "var(--text-secondary)" }}>Page {page}</span>
        <button className="btn-primary" onClick={() => setPage((p) => p + 1)} disabled={isFetching}>
          Next
        </button>
      </div>
    </div>
  );
}
export { PopularPage as Component };
