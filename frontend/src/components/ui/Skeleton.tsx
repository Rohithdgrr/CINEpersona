interface Props {
  width?: string;
  height?: string;
  count?: number;
  variant?: "text" | "rect" | "circle";
}

export default function Skeleton({ width = "100%", height = "16px", count = 1, variant = "text" }: Props) {
  const items = Array.from({ length: count });
  const style: React.CSSProperties = {
    width,
    height,
    borderRadius: variant === "circle" ? "50%" : variant === "text" ? "6px" : "8px",
    background: "linear-gradient(90deg, #111 25%, #1a1a1a 50%, #111 75%)",
    backgroundSize: "200% 100%",
    animation: "shimmer 1.5s infinite",
    marginBottom: count > 1 ? "12px" : 0,
  };

  return (
    <>
      {items.map((_, i) => (
        <div key={i} style={style} aria-hidden="true" />
      ))}
    </>
  );
}
