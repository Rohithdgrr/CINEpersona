import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.schemas.recommendation import (
    RecommendRequest,
    RecommendResponse,
    ChatRequest,
    ChatResponse,
    AgentUnderstanding,
    MovieRecommendation,
)
from app.agent.cinepersona_agent import CinePersonaAgent

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Agent"])


@router.post("/recommend", response_model=RecommendResponse)
async def recommend(payload: RecommendRequest, db: AsyncSession = Depends(get_db)):
    try:
        agent = CinePersonaAgent(db)
        result = await agent.run(
            user_id=payload.user_id,
            query=payload.query,
            limit=payload.limit,
        )

        # Safely build AgentUnderstanding, filtering to known fields
        understanding_data = result.get("understanding", {})
        understanding = AgentUnderstanding(
            mood=understanding_data.get("mood", ""),
            energy=understanding_data.get("energy", ""),
            intent=understanding_data.get("intent", ""),
            genres=understanding_data.get("genres", []),
            positive_preferences=understanding_data.get("positive_preferences", []),
            negative_preferences=understanding_data.get("negative_preferences", []),
        )

        return RecommendResponse(
            session_id=result["session_id"],
            understanding=understanding,
            confidence=result["confidence"],
            recommendations=[
                MovieRecommendation(**r) for r in result["recommendations"]
            ],
        )
    except Exception as e:
        logger.error("Recommend endpoint failed: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Recommendation failed: {str(e)}")


@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest, db: AsyncSession = Depends(get_db)):
    try:
        agent = CinePersonaAgent(db)
        result = await agent.chat(
            user_id=payload.user_id,
            session_id=payload.session_id,
            message=payload.message,
        )
        return ChatResponse(
            session_id=result["session_id"],
            message=result["message"],
            recommendations=[
                MovieRecommendation(**r) for r in result.get("recommendations", [])
            ],
        )
    except Exception as e:
        logger.error("Chat endpoint failed: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")
