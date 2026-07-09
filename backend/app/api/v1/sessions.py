import json
from typing import Annotated

from fastapi import APIRouter, Depends, Path
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.db import repositories

router = APIRouter(tags=["Sessions"])

SessionId = Annotated[str, Path(min_length=1, max_length=200)]


class SessionMessagesResponse(BaseModel):
    session_id: str
    query: str | None = None
    movie_ids: list[int] = []
    messages: list[dict] = []


@router.get("/{session_id}/messages", response_model=SessionMessagesResponse)
async def get_session_messages(
    session_id: SessionId,
    db: AsyncSession = Depends(get_db),
):
    session = await repositories.get_session(db, session_id)
    if not session:
        return SessionMessagesResponse(session_id=session_id)
    messages = session.chat_messages or []
    return SessionMessagesResponse(
        session_id=session_id,
        query=session.query,
        movie_ids=json.loads(session.recommended_movie_ids or "[]"),
        messages=messages,
    )
