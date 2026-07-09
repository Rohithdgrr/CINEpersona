interface Props {
  movie: { match_score: number; title: string; overview: string };
}

export default function MatchBreakdown({ movie }: Props) {
  const score = movie.match_score;
  const maxScore = 100;

  return (
    <div className="match-breakdown">
      <h4>Why CinePersona chose this</h4>
      <div className="bar-row">
        <span className="bar-label">Overall Match</span>
        <div className="bar-track">
          <div className="bar-fill" style={{ width: `${(score / maxScore) * 100}%` }} />
        </div>
        <span className="bar-value">{score}%</span>
      </div>
      <p className="breakdown-note">
        Score is computed from semantic similarity, persona affinity, mood alignment, context, quality, novelty, and diversity — with penalties for watched, disliked, or mood-conflict movies.
      </p>
    </div>
  );
}
