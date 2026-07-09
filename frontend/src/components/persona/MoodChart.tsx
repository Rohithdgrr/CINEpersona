import type { UserPersona } from "../../types/user";

interface Props {
  persona: UserPersona;
}

export default function MoodChart({ persona }: Props) {
  const affinities = persona.persona.genre_affinities || {};
  const entries = Object.entries(affinities).sort(([, a], [, b]) => b - a);

  if (entries.length === 0) {
    return (
      <div className="mood-chart">
        <h3>Genre Preferences</h3>
        <p className="empty-state">No preferences yet. Start liking movies!</p>
      </div>
    );
  }

  return (
    <div className="mood-chart">
      <h3>Genre Preferences</h3>
      {entries.map(([genre, score]) => (
        <div key={genre} className="chart-row">
          <span className="chart-label">{genre}</span>
          <div className="chart-track">
            <div className="chart-fill" style={{ width: `${(score / 10) * 100}%` }} />
          </div>
          <span className="chart-value">{Math.round((score / 10) * 100)}%</span>
        </div>
      ))}
    </div>
  );
}
