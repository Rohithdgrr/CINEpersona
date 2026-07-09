import { useState, useEffect, useRef, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { X, Heart, Eye, Bookmark } from "lucide-react";
import type { MovieRecommendation } from "../../types/agent";
import type { FeedbackAction } from "../../types/user";
import type { MovieSearchResult } from "../../types/movie";
import MatchBreakdown from "./MatchBreakdown";
import { getSimilarMovies } from "../../api/movie.api";
import { imageUrl, PLACEHOLDER } from "../../lib/tmdb-image";

function imgError(e: React.SyntheticEvent<HTMLImageElement>) {
  e.currentTarget.src = PLACEHOLDER;
}

const FOCUSABLE = 'a[href], button:not([disabled]), textarea, input, select, [tabindex]:not([tabindex="-1"])';

interface Props {
  movie: MovieRecommendation | null;
  onClose: () => void;
  onFeedback: (movieId: number, action: FeedbackAction) => void;
}

export default function MovieModal({ movie, onClose, onFeedback }: Props) {
  const [similars, setSimilars] = useState<MovieSearchResult[]>([]);
  const contentRef = useRef<HTMLDivElement>(null);
  const previousFocus = useRef<HTMLElement | null>(null);

  const trapFocus = useCallback((e: KeyboardEvent) => {
    if (e.key !== "Tab" || !contentRef.current) return;
    const els = contentRef.current.querySelectorAll<HTMLElement>(FOCUSABLE);
    if (!els.length) return;
    const first = els[0];
    const last = els[els.length - 1];
    if (e.shiftKey && document.activeElement === first) {
      e.preventDefault();
      last.focus();
    } else if (!e.shiftKey && document.activeElement === last) {
      e.preventDefault();
      first.focus();
    }
  }, []);

  useEffect(() => {
    if (!movie?.movie_id) {
      setSimilars([]);
      return;
    }
    const abort = new AbortController();
    getSimilarMovies(movie.movie_id, 4)
      .then((res) => { if (!abort.signal.aborted) setSimilars(res); })
      .catch(() => {});
    return () => abort.abort();
  }, [movie?.movie_id]);

  useEffect(() => {
    if (!movie) return;
    previousFocus.current = document.activeElement as HTMLElement;
    document.body.style.overflow = "hidden";
    requestAnimationFrame(() => {
      const first = contentRef.current?.querySelector<HTMLElement>(FOCUSABLE);
      first?.focus();
    });
    function handleKey(e: KeyboardEvent) {
      if (e.key === "Escape") onClose();
      trapFocus(e);
    }
    document.addEventListener("keydown", handleKey);
    return () => {
      document.removeEventListener("keydown", handleKey);
      document.body.style.overflow = "";
      previousFocus.current?.focus();
    };
  }, [movie, onClose, trapFocus]);

  return (
    <AnimatePresence>
      {movie && (
        <motion.div
          className="modal-overlay"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          onClick={onClose}
        >
          <motion.div
            ref={contentRef}
            className="modal-content"
            initial={{ opacity: 0, scale: 0.9, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.9 }}
            onClick={(e) => e.stopPropagation()}
            role="dialog"
            aria-modal="true"
            aria-label={`Details for ${movie?.title || "movie"}`}
          >
            <button className="modal-close" onClick={onClose} aria-label="Close details">
              <X size={20} />
            </button>
            {movie.poster_url && (
              <div className="modal-backdrop">
                <img src={movie.poster_url} alt={movie.title} loading="lazy" onError={imgError} />
              </div>
            )}
            <div className="modal-body">
              <div className="modal-header">
                <h2>{movie.title}</h2>
                <span className="modal-score">{movie.match_score}% match</span>
              </div>
              <p className="modal-overview">{movie.overview}</p>
              <p className="modal-reason">{movie.reason}</p>
              <MatchBreakdown movie={movie} />
              {similars.length > 0 && (
                <div className="similar-section">
                  <h4>More Like This</h4>
                  <div className="similar-grid">
                    {similars.map((s) => (
                      <div key={s.id} className="similar-item">
                        <img src={s.poster_path ? imageUrl(s.poster_path, "w185") : PLACEHOLDER} alt={s.title} loading="lazy" onError={imgError} />
                        <span>{s.title}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
              <div className="modal-actions">
                <button className="action-btn" onClick={() => onFeedback(movie.movie_id, "like")} aria-label="Like this movie">
                  <Heart size={18} /> Like
                </button>
                <button className="action-btn" onClick={() => onFeedback(movie.movie_id, "watched")} aria-label="Mark as watched">
                  <Eye size={18} /> Watched
                </button>
                <button className="action-btn" onClick={() => onFeedback(movie.movie_id, "save")} aria-label="Save for later">
                  <Bookmark size={18} /> Save
                </button>
                <button className="action-btn" onClick={() => onFeedback(movie.movie_id, "reject")} aria-label="Skip this movie">
                  <X size={18} /> Skip
                </button>
              </div>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
