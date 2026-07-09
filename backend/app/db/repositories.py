import json
from datetime import datetime, timezone, timedelta

from sqlalchemy import select, delete, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User, Persona, Feedback, Session, Movie


async def get_or_create_user(db: AsyncSession, user_id: str) -> User:
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        try:
            user = User(id=user_id)
            db.add(user)
            await db.commit()
        except Exception:
            await db.rollback()
            result = await db.execute(select(User).where(User.id == user_id))
            user = result.scalar_one_or_none()
    return user


async def update_user_active(db: AsyncSession, user_id: str):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user:
        user.last_active = datetime.now(timezone.utc)
        await db.commit()


async def get_persona(db: AsyncSession, user_id: str) -> dict:
    result = await db.execute(
        select(Persona).where(Persona.user_id == user_id).order_by(Persona.id.desc())
    )
    persona = result.scalar_one_or_none()
    if persona and persona.persona_data:
        return dict(persona.persona_data)
    return {}


async def save_persona(db: AsyncSession, user_id: str, persona_data: dict):
    result = await db.execute(
        select(Persona).where(Persona.user_id == user_id).order_by(Persona.id.desc())
    )
    existing = result.scalar_one_or_none()
    if existing:
        existing.persona_data = persona_data
    else:
        db.add(Persona(user_id=user_id, persona_data=persona_data))
    await db.commit()


async def delete_persona(db: AsyncSession, user_id: str):
    await db.execute(delete(Persona).where(Persona.user_id == user_id))
    await db.commit()


async def add_feedback(
    db: AsyncSession, user_id: str, movie_id: int, action: str
) -> Feedback:
    fb = Feedback(user_id=user_id, movie_id=movie_id, action=action)
    db.add(fb)
    await db.commit()
    await db.refresh(fb)
    return fb


async def remove_feedback(db: AsyncSession, feedback_id: int, user_id: str) -> bool:
    result = await db.execute(
        select(Feedback).where(Feedback.id == feedback_id, Feedback.user_id == user_id)
    )
    fb = result.scalar_one_or_none()
    if not fb:
        return False
    await db.delete(fb)
    await db.commit()
    return True


async def get_feedback_history(
    db: AsyncSession, user_id: str
) -> list[dict]:
    result = await db.execute(
        select(Feedback, Movie.title)
        .outerjoin(Movie, Feedback.movie_id == Movie.id)
        .where(Feedback.user_id == user_id)
        .order_by(Feedback.created_at.desc())
    )
    rows = result.all()
    return [
        {
            "id": fb.id,
            "movie_id": fb.movie_id,
            "title": title or "",
            "action": fb.action,
            "created_at": fb.created_at.isoformat(),
        }
        for fb, title in rows
    ]


async def get_feedback_by_action(
    db: AsyncSession, user_id: str, action: str
) -> list[dict]:
    result = await db.execute(
        select(Feedback, Movie.title)
        .outerjoin(Movie, Feedback.movie_id == Movie.id)
        .where(Feedback.user_id == user_id, Feedback.action == action)
        .order_by(Feedback.created_at.desc())
    )
    rows = result.all()
    return [
        {"id": fb.id, "movie_id": fb.movie_id, "title": title or ""}
        for fb, title in rows
    ]


async def get_user_history(db: AsyncSession, user_id: str) -> list[Session]:
    result = await db.execute(
        select(Session)
        .where(Session.user_id == user_id)
        .order_by(Session.created_at.desc())
    )
    return list(result.scalars().all())


async def save_session(db: AsyncSession, session: Session):
    db.add(session)
    await db.commit()


async def get_session(db: AsyncSession, session_id: str) -> Session | None:
    result = await db.execute(select(Session).where(Session.id == session_id))
    return result.scalar_one_or_none()


async def update_session_messages(
    db: AsyncSession, session_id: str, messages: list[dict]
):
    await db.execute(
        update(Session)
        .where(Session.id == session_id)
        .values(chat_messages=messages)
    )
    await db.commit()


async def clear_user_memory(db: AsyncSession, user_id: str):
    await db.execute(delete(Persona).where(Persona.user_id == user_id))
    await db.execute(delete(Feedback).where(Feedback.user_id == user_id))
    await db.execute(delete(Session).where(Session.user_id == user_id))
    await db.commit()


async def cleanup_old_sessions(db: AsyncSession, days: int = 30):
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    await db.execute(delete(Session).where(Session.created_at < cutoff))
    await db.commit()


async def get_watched_movie_ids(db: AsyncSession, user_id: str) -> set[int]:
    result = await db.execute(
        select(Feedback).where(
            Feedback.user_id == user_id, Feedback.action.in_(["watched", "reject"])
        )
    )
    return {fb.movie_id for fb in result.scalars().all()}


async def get_liked_movie_ids(db: AsyncSession, user_id: str) -> set[int]:
    result = await db.execute(
        select(Feedback).where(
            Feedback.user_id == user_id, Feedback.action == "like"
        )
    )
    return {fb.movie_id for fb in result.scalars().all()}


async def get_disliked_movie_ids(db: AsyncSession, user_id: str) -> set[int]:
    result = await db.execute(
        select(Feedback).where(
            Feedback.user_id == user_id, Feedback.action == "dislike"
        )
    )
    return {fb.movie_id for fb in result.scalars().all()}
