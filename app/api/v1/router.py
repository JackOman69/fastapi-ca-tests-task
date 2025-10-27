from fastapi import APIRouter

from app.api.v1.endpoints import activities, buildings, organizations

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(buildings.router)
api_router.include_router(activities.router)
api_router.include_router(organizations.router)
