import type { UserPersona } from "../../types/user";

interface Props {
  persona: UserPersona;
}

export default function ThemeTags({ persona }: Props) {
  const themes = persona.persona.favorite_themes || [];

  return (
    <div className="theme-tags">
      <h3>Your Themes</h3>
      <div className="tags">
        {themes.length === 0 && <p className="empty-state">No themes yet.</p>}
        {themes.map((theme) => (
          <span key={theme} className="tag">
            {theme.replace(/_/g, " ")}
          </span>
        ))}
      </div>
    </div>
  );
}
