from pydantic import BaseModel
from datetime import datetime


class UserPersona(BaseModel):
    user_id: str
    persona: dict


class HistoryItem(BaseModel):
    session_id: str
    query: str
    understanding: dict = {}
    recommended_movie_ids: list[int] = []
    created_at: datetime | None = None


class UserHistory(BaseModel):
    user_id: str
    history: list[HistoryItem]


class SavedItem(BaseModel):
    movie_id: int
    title: str
    poster_url: str = ""
    overview: str = ""
    feedback_id: int | None = None


class SavedResponse(BaseModel):
    user_id: str
    saved: list[SavedItem]
