import type { UserPersona } from "../../types/user";

interface Props {
  persona: UserPersona;
}

export default function PersonaHeader({ persona }: Props) {
  const p = persona.persona;
  return (
    <div className="persona-header">
      <div className="persona-avatar">
        {p.name?.charAt(0) || "?"}
      </div>
      <div>
        <h2>{p.name || "Movie Persona"}</h2>
        <p className="persona-desc">{p.description || "Getting to know your taste..."}</p>
      </div>
    </div>
  );
}
