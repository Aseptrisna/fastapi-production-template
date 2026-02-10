from datetime import datetime, timezone

import jwt

from sqlalchemy.ext.asyncio import AsyncSession

from app.common.exceptions import BadRequestException, UnauthorizedException
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.domains.auth.models import User
from app.domains.auth.repository import UserRepository
from app.domains.auth.schemas import (
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    UserRead,
)


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = UserRepository(session)

    async def register(self, data: RegisterRequest) -> UserRead:
        async with self.session.begin():
            existing = await self.repo.get_by_email(data.email)
            if existing:
                raise BadRequestException(message="Email already registered")

            user = User(
                email=data.email,
                hashed_password=hash_password(data.password),
                full_name=data.full_name,
            )
            user = await self.repo.create(user)

        return UserRead.model_validate(user)

    async def login(self, data: LoginRequest) -> TokenResponse:
        async with self.session.begin():
            user = await self.repo.get_by_email(data.email)
            if not user or not verify_password(data.password, user.hashed_password):
                raise UnauthorizedException(message="Invalid email or password")

            if not user.is_active:
                raise UnauthorizedException(message="Account is deactivated")

            user.last_login_at = datetime.now(timezone.utc)

        return TokenResponse(
            access_token=create_access_token(str(user.id), extra={"role": user.role}),
            refresh_token=create_refresh_token(str(user.id)),
        )

    async def refresh(self, data: RefreshRequest) -> TokenResponse:
        try:
            payload = decode_token(data.refresh_token)
        except jwt.PyJWTError:
            raise UnauthorizedException(message="Invalid or expired refresh token")

        if payload.get("type") != "refresh":
            raise UnauthorizedException(message="Invalid token type")

        user_id = payload["sub"]

        async with self.session.begin():
            user = await self.repo.get_by_id(user_id)
            if not user or not user.is_active:
                raise UnauthorizedException(message="User not found or deactivated")

        return TokenResponse(
            access_token=create_access_token(str(user.id), extra={"role": user.role}),
            refresh_token=create_refresh_token(str(user.id)),
        )

    async def get_me(self, user_id: str) -> UserRead:
        async with self.session.begin():
            user = await self.repo.get_by_id(user_id)
            if not user:
                raise UnauthorizedException(message="User not found")
        return UserRead.model_validate(user)
