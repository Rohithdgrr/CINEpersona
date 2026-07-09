import api from "../lib/axios";
import type { MovieDetail, MovieSearchResult } from "../types/movie";

export async function getMovie(id: number): Promise<MovieDetail> {
  const { data } = await api.get(`/movies/${id}`);
  return data;
}

export async function searchMovies(q: string, limit = 20): Promise<MovieSearchResult[]> {
  const { data } = await api.get("/movies/search", { params: { q, limit } });
  return data;
}

export async function getSimilarMovies(id: number, limit = 10): Promise<MovieSearchResult[]> {
  const { data } = await api.get(`/movies/${id}/similar`, { params: { limit } });
  return data;
}

export async function getPopularMovies(page = 1): Promise<MovieSearchResult[]> {
  const { data } = await api.get("/movies/popular", { params: { page } });
  return data;
}
