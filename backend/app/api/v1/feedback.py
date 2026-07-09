from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.db import repositories
from app.schemas.recommendation import FeedbackCreate, FeedbackResponse
from app.tools.corpus_tool import get_movie_by_id
from app.tools.memory_tool import update_persona_from_feedback

router = APIRouter(tags=["Feedback"])


@router.post("", response_model=FeedbackResponse)
async def submit_feedback(
    payload: FeedbackCreate,
    db: AsyncSession = Depends(get_db),
):
    await repositories.add_feedback(
        db,
        user_id=payload.user_id,
        movie_id=payload.movie_id,
        action=payload.action,
    )

    movie = await get_movie_by_id(db, payload.movie_id)
    if movie:
        await update_persona_from_feedback(
            db,
            user_id=payload.user_id,
            movie=movie,
            action=payload.action,
        )

    action_labels = {
        "like": "We'll remember you liked this!",
        "dislike": "Noted! We'll avoid similar movies.",
        "watched": "Great, we'll track your watch history.",
        "reject": "Understood. We'll skip this one next time.",
        "save": "Saved to your list!",
    }

    return FeedbackResponse(
        success=True,
        message=action_labels.get(
            payload.action, "Feedback recorded."
        ),
    )
