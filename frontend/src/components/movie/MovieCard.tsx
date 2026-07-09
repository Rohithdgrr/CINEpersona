import { memo } from "react";
import { motion } from "framer-motion";
import { Heart, X, Eye, Bookmark } from "lucide-react";
import type { MovieRecommendation } from "../../types/agent";
import type { FeedbackAction } from "../../types/user";
import { imageUrl, PLACEHOLDER } from "../../lib/tmdb-image";

function imgError(e: React.SyntheticEvent<HTMLImageElement>) {
  e.currentTarget.src = PLACEHOLDER;
}

interface Props {
  movie: MovieRecommendation;
  index: number;
  onFeedback: (movieId: number, action: FeedbackAction) => void;
  onClick: () => void;
}

const MovieCard = memo(function MovieCard({ movie, index, onFeedback, onClick }: Props) {
  return (
    <motion.article
      className="movie-card"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: 0.1 * (index + 1) }}
    >
      <div className="card-poster" onClick={onClick} style={{ cursor: "pointer" }} role="button" tabIndex={0} aria-label={`View details for ${movie.title}`} onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") onClick(); }}>
        {movie.poster_url && <img src={imageUrl(movie.poster_url, "w342")} alt={movie.title} loading="lazy" onError={imgError} />}
        <div className="card-score">{movie.match_score}%</div>
      </div>
      <div className="card-body">
        <h3>{movie.title}</h3>
        <p className="card-reason">{movie.reason.slice(0, 100)}...</p>
        <div className="card-actions">
          <button className="icon-btn" onClick={() => onFeedback(movie.movie_id, "like")} aria-label="Like">
            <Heart size={16} />
          </button>
          <button className="icon-btn" onClick={() => onFeedback(movie.movie_id, "dislike")} aria-label="Dislike">
            <X size={16} />
          </button>
          <button className="icon-btn" onClick={() => onFeedback(movie.movie_id, "watched")} aria-label="Mark as watched">
            <Eye size={16} />
          </button>
          <button className="icon-btn" onClick={() => onFeedback(movie.movie_id, "save")} aria-label="Save for later">
            <Bookmark size={16} />
          </button>
        </div>
      </div>
    </motion.article>
  );
});

export default MovieCard;
