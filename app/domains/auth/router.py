from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_current_user, get_db
from app.common.responses import success_response
from app.domains.auth.schemas import LoginRequest, RefreshRequest, RegisterRequest
from app.domains.auth.service import AuthService

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    user = await service.register(body)
    return success_response(data=user.model_dump(mode="json"), message="Registration successful", code="CREATED")


@router.post("/login")
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    tokens = await service.login(body)
    return success_response(data=tokens.model_dump(), message="Login successful")


@router.post("/refresh")
async def refresh(body: RefreshRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    tokens = await service.refresh(body)
    return success_response(data=tokens.model_dump(), message="Token refreshed")


@router.get("/me")
async def me(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    service = AuthService(db)
    user = await service.get_me(current_user["sub"])
    return success_response(data=user.model_dump(mode="json"))
