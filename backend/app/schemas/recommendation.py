from pydantic import BaseModel, Field


class RecommendRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=100)
    query: str = Field(min_length=3, max_length=500)
    limit: int = Field(default=3, ge=1, le=10)


class ChatRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=100)
    session_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=500)


class MovieRecommendation(BaseModel):
    movie_id: int
    title: str
    match_score: float
    reason: str
    poster_url: str = ""
    backdrop_url: str = ""
    overview: str = ""
    warnings: list[str] = []


class AgentUnderstanding(BaseModel):
    mood: str = ""
    energy: str = ""
    intent: str = ""
    genres: list[str] = []
    positive_preferences: list[str] = []
    negative_preferences: list[str] = []


class RecommendResponse(BaseModel):
    session_id: str
    understanding: AgentUnderstanding
    confidence: float
    recommendations: list[MovieRecommendation]


class ChatResponse(BaseModel):
    session_id: str
    message: str
    recommendations: list[MovieRecommendation] = []


class FeedbackCreate(BaseModel):
    user_id: str = Field(min_length=1, max_length=100)
    movie_id: int
    action: str = Field(pattern="^(like|dislike|watched|reject|save)$")


class FeedbackResponse(BaseModel):
    success: bool
    message: str
