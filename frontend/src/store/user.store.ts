import { create } from "zustand";

function generateUserId(): string {
  const existing = localStorage.getItem("cinepersona_user_id");
  if (existing) return existing;
  const id = `user_${Math.random().toString(36).substring(2, 10)}`;
  localStorage.setItem("cinepersona_user_id", id);
  return id;
}

interface UserState {
  userId: string;
}

export const useUserStore = create<UserState>(() => ({
  userId: generateUserId(),
}));
