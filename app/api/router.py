from fastapi import APIRouter

from app.api.routes import auth, health, houses, quotes, users

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(houses.router)
api_router.include_router(quotes.router)
