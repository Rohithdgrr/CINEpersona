from fastapi import APIRouter

from app.api.v1 import agent, movies, feedback, users, health, sessions

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(agent.router, prefix="/agent")
api_router.include_router(movies.router, prefix="/movies")
api_router.include_router(feedback.router, prefix="/feedback")
api_router.include_router(users.router, prefix="/users")
api_router.include_router(health.router)
api_router.include_router(sessions.router, prefix="/sessions")
