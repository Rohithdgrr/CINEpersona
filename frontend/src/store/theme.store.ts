import { create } from "zustand";

type Theme = "light" | "dark";

function getStoredTheme(): Theme {
  if (typeof localStorage !== "undefined") {
    const v = localStorage.getItem("theme");
    if (v === "light" || v === "dark") return v;
  }
  return "light";
}

const stored = getStoredTheme();

interface ThemeState {
  theme: Theme;
  toggle: () => void;
}

export const useThemeStore = create<ThemeState>((set) => ({
  theme: stored,
  toggle: () =>
    set((s) => {
      const next = s.theme === "light" ? "dark" : "light";
      localStorage.setItem("theme", next);
      return { theme: next };
    }),
}));
