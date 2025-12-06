from fastapi import APIRouter

from app.api.v1 import (
    ai,
    auth,
    gamification,
    health,
    moderation,
    objects,
    reviews,
    stats,
    users,
)

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(gamification.router, prefix="/gamification", tags=["gamification"])
api_router.include_router(objects.router, prefix="/objects", tags=["objects"])
api_router.include_router(reviews.router, prefix="/reviews", tags=["reviews"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(stats.router, prefix="/stats", tags=["stats"])
api_router.include_router(moderation.router, prefix="/moderation", tags=["moderation"])
api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(ai.router, prefix="/ai", tags=["ai"])
