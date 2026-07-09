from pydantic import BaseModel


class MovieOut(BaseModel):
    id: int
    title: str
    overview: str = ""
    poster_path: str | None = None
    backdrop_path: str | None = None
    release_date: str = ""
    vote_average: float = 0
    genres: list[str] = []


class MovieDetail(MovieOut):
    original_title: str | None = None
    original_language: str | None = None
    popularity: float = 0
    vote_count: int = 0
    backdrop_path: str | None = None
    runtime: int | None = None


class MovieSearchResult(BaseModel):
    id: int
    title: str
    overview: str = ""
    poster_path: str | None = None
    release_date: str = ""
    vote_average: float = 0
