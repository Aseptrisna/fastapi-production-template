from fastapi import APIRouter

from app.domains.activities.router import router as activities_router
from app.domains.auth.router import router as auth_router

api_v1_router = APIRouter(prefix="/api/v1")

api_v1_router.include_router(auth_router)
api_v1_router.include_router(activities_router)
