import api from "../lib/axios";
import type { UserPersona, UserHistory } from "../types/user";

export async function getPersona(userId: string): Promise<UserPersona> {
  const { data } = await api.get(`/users/${userId}/persona`);
  return data;
}

export async function getHistory(userId: string): Promise<UserHistory> {
  const { data } = await api.get(`/users/${userId}/history`);
  return data;
}

export async function clearMemory(userId: string): Promise<{ success: boolean; message: string }> {
  const { data } = await api.delete(`/users/${userId}/memory`);
  return data;
}

export interface SavedItem {
  movie_id: number;
  title: string;
  poster_url: string;
  overview: string;
  feedback_id?: number;
}

export async function getSavedMovies(userId: string): Promise<{ user_id: string; saved: SavedItem[] }> {
  const { data } = await api.get(`/users/${userId}/saved`);
  return data;
}
