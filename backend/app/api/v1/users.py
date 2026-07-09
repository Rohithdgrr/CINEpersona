import json
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.db import repositories
from app.schemas.user import UserPersona, UserHistory, HistoryItem, SavedItem, SavedResponse
from app.tools.corpus_tool import get_movie_by_id, get_movies_by_ids
from app.tools.memory_tool import load_persona

UserId = Annotated[str, Path(min_length=1, max_length=100)]

router = APIRouter(tags=["Users"])


@router.get("/{user_id}/persona", response_model=UserPersona)
async def get_persona(
    user_id: UserId,
    db: AsyncSession = Depends(get_db),
):
    persona = await load_persona(db, user_id)
    return UserPersona(user_id=user_id, persona=persona)


@router.put("/{user_id}/persona", response_model=UserPersona)
async def update_persona(
    user_id: UserId,
    persona_data: dict,
    db: AsyncSession = Depends(get_db),
):
    await repositories.save_persona(db, user_id, persona_data)
    return UserPersona(user_id=user_id, persona=persona_data)


@router.delete("/{user_id}/persona", response_model=dict)
async def delete_persona(
    user_id: UserId,
    db: AsyncSession = Depends(get_db),
):
    await repositories.delete_persona(db, user_id)
    return {"success": True, "message": "Persona deleted."}


@router.get("/{user_id}/history", response_model=UserHistory)
async def get_history(
    user_id: UserId,
    db: AsyncSession = Depends(get_db),
):
    sessions = await repositories.get_user_history(db, user_id)
    items = []
    for s in sessions:
        try:
            understanding = json.loads(s.understanding_json)
        except (json.JSONDecodeError, TypeError):
            understanding = {}
        try:
            movie_ids = json.loads(s.recommended_movie_ids)
        except (json.JSONDecodeError, TypeError):
            movie_ids = []
        items.append(
            HistoryItem(
                session_id=s.id,
                query=s.query,
                understanding=understanding,
                recommended_movie_ids=movie_ids,
                created_at=s.created_at,
            )
        )
    return UserHistory(user_id=user_id, history=items)


@router.get("/{user_id}/saved", response_model=SavedResponse)
async def get_saved(
    user_id: UserId,
    db: AsyncSession = Depends(get_db),
):
    feedbacks = await repositories.get_feedback_history(db, user_id)
    saved_fbs = [fb for fb in feedbacks if fb.get("action") == "save"]
    if not saved_fbs:
        return SavedResponse(user_id=user_id, saved=[])
    movie_ids = [fb["movie_id"] for fb in saved_fbs]
    movies = await get_movies_by_ids(db, movie_ids)
    movie_map = {m["id"]: m for m in movies}
    saved = []
    for fb in saved_fbs:
        mid = fb["movie_id"]
        movie = movie_map.get(mid)
        if movie:
            poster = movie.get("poster_path", "")
            saved.append(
                SavedItem(
                    movie_id=mid,
                    title=movie.get("title", fb.get("title", "")),
                    poster_url=f"https://image.tmdb.org/t/p/w185{poster}" if poster else "",
                    overview=movie.get("overview", ""),
                    feedback_id=fb.get("id"),
                )
            )
    return SavedResponse(user_id=user_id, saved=saved)


@router.delete("/{user_id}/memory")
async def clear_memory(
    user_id: UserId,
    db: AsyncSession = Depends(get_db),
):
    await repositories.clear_user_memory(db, user_id)
    return {"success": True, "message": "Memory cleared."}


@router.delete("/{user_id}/feedback/{feedback_id}")
async def undo_feedback(
    user_id: UserId,
    feedback_id: int = Path(gt=0),
    db: AsyncSession = Depends(get_db),
):
    removed = await repositories.remove_feedback(db, feedback_id, user_id)
    if not removed:
        raise HTTPException(status_code=404, detail="Feedback not found")
    return {"success": True, "message": "Feedback removed."}


@router.get("/{user_id}/feedback")
async def list_feedback(
    user_id: UserId,
    db: AsyncSession = Depends(get_db),
):
    return await repositories.get_feedback_history(db, user_id)
