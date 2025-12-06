from fastapi import APIRouter

from . import auth, objects, reviews, users

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(objects.router, prefix="/objects", tags=["objects"])
api_router.include_router(reviews.router, prefix="/reviews", tags=["reviews"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
# stats, moderation, ocr подключим позже
