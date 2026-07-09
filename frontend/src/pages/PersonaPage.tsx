import { useUserStore } from "../store/user.store";
import { usePersona } from "../hooks/usePersona";
import PersonaHeader from "../components/persona/PersonaHeader";
import MoodChart from "../components/persona/MoodChart";
import ThemeTags from "../components/persona/ThemeTags";
import Skeleton from "../components/ui/Skeleton";

export default function PersonaPage() {
  const userId = useUserStore((s) => s.userId);
  const { data: persona, isLoading, error, refetch } = usePersona(userId);

  if (isLoading) {
    return (
      <div className="persona-page">
        <div className="persona-header">
          <Skeleton width="64px" height="64px" variant="circle" />
          <div style={{ flex: 1 }}>
            <Skeleton width="200px" height="24px" />
            <Skeleton width="300px" height="14px" />
          </div>
        </div>
        <section className="persona-section">
          <Skeleton width="120px" height="18px" />
          <div className="style-grid">
            {[1, 2, 3].map((i) => (
              <div key={i} className="style-item">
                <Skeleton width="60px" height="12px" />
                <Skeleton width="40px" height="20px" />
              </div>
            ))}
          </div>
        </section>
      </div>
    );
  }

  if (error || !persona) {
    return (
      <div className="persona-page">
        <div className="error-card">
          <p>Could not load persona.</p>
          <button className="btn-primary" onClick={() => refetch()}>Try Again</button>
        </div>
      </div>
    );
  }

  const p = persona.persona;

  return (
    <div className="persona-page">
      <h1>Your Movie Persona</h1>
      <PersonaHeader persona={persona} />

      <section className="persona-section">
        <h3>Watching Style</h3>
        <div className="style-grid">
          <div className="style-item">
            <span className="style-label">Pace</span>
            <span className="style-value">{p.preferred_pace || "Medium"}</span>
          </div>
          <div className="style-item">
            <span className="style-label">Complexity</span>
            <span className="style-value">{p.complexity_preference || 5}/10</span>
          </div>
          <div className="style-item">
            <span className="style-label">Darkness Tolerance</span>
            <span className="style-value">{p.darkness_tolerance || 5}/10</span>
          </div>
        </div>
      </section>

      <section className="persona-section">
        <ThemeTags persona={persona} />
      </section>

      <section className="persona-section">
        <MoodChart persona={persona} />
      </section>
    </div>
  );
}
export { PersonaPage as Component };
