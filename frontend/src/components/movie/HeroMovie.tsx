import { motion } from "framer-motion";
import { Heart, X, Eye, Bookmark } from "lucide-react";
import type { MovieRecommendation } from "../../types/agent";
import type { FeedbackAction } from "../../types/user";
import { imageUrl, PLACEHOLDER } from "../../lib/tmdb-image";

interface Props {
  movie: MovieRecommendation;
  onFeedback: (movieId: number, action: FeedbackAction) => void;
}

export default function HeroMovie({ movie, onFeedback }: Props) {
  const backdropSrc = movie.backdrop_url || movie.poster_url;
  const bgImage = backdropSrc
    ? `linear-gradient(to top, var(--bg) 0%, transparent 60%), url(${backdropSrc})`
    : "none";

  return (
    <motion.article
      className="hero-movie"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      aria-label={`Top recommendation: ${movie.title}`}
    >
      <div
        className="hero-backdrop"
        style={{
          backgroundImage: bgImage,
          backgroundSize: "cover",
          backgroundPosition: "center",
        }}
        role="img"
        aria-label={`Backdrop for ${movie.title}`}
      >
        <div className="hero-overlay">
          <span className="match-badge">{movie.match_score}% MATCH</span>
          <h2 className="hero-title">{movie.title}</h2>
          <p className="hero-overview">{movie.overview}</p>
          <p className="hero-reason">"{movie.reason}"</p>
          {movie.warnings.length > 0 && (
            <div className="warnings">
              {movie.warnings.map((w, i) => (
                <span key={i} className="warning-tag">⚠ {w}</span>
              ))}
            </div>
          )}
          <div className="hero-actions">
            <button className="action-btn" onClick={() => onFeedback(movie.movie_id, "like")} aria-label="Like this movie">
              <Heart size={20} /> Like
            </button>
            <button className="action-btn" onClick={() => onFeedback(movie.movie_id, "watched")} aria-label="Mark as watched">
              <Eye size={20} /> Watched
            </button>
            <button className="action-btn" onClick={() => onFeedback(movie.movie_id, "reject")} aria-label="Skip this movie">
              <X size={20} /> Skip
            </button>
            <button className="action-btn" onClick={() => onFeedback(movie.movie_id, "save")} aria-label="Save for later">
              <Bookmark size={20} /> Save
            </button>
          </div>
        </div>
      </div>
    </motion.article>
  );
}
