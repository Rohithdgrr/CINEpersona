export function imageUrl(path?: string | null, size = "w500"): string {
  if (!path) return "";
  return `https://image.tmdb.org/t/p/${size}${path}`;
}

export function backdropUrl(path?: string | null): string {
  if (!path) return "";
  return `https://image.tmdb.org/t/p/original${path}`;
}

export const PLACEHOLDER =
  "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='300' height='450' fill='%23111'%3E%3Crect width='300' height='450'/%3E%3Ctext x='150' y='225' text-anchor='middle' fill='%23555' font-size='48'%3E🎬%3C/text%3E%3C/svg%3E";
