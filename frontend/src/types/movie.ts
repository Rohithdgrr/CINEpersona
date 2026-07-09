export interface Movie {
  id: number;
  title: string;
  overview: string;
  poster_path: string | null;
  release_date: string;
  vote_average: number;
  genres: string[];
}

export interface MovieDetail extends Movie {
  original_title: string | null;
  original_language: string | null;
  popularity: number;
  vote_count: number;
}

export interface MovieSearchResult {
  id: number;
  title: string;
  overview: string;
  poster_path: string | null;
  release_date: string;
  vote_average: number;
}
