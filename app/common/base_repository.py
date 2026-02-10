"""
Generic base repository — inherit to get standard CRUD for any model.

Usage:
    class ActivityRepository(BaseRepository[Activity]):
        def __init__(self, session: AsyncSession):
            super().__init__(Activity, session)

        # Add domain-specific queries here
"""

import uuid
from typing import Generic, TypeVar

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    def __init__(self, model: type[ModelType], session: AsyncSession) -> None:
        self.model = model
        self.session = session

    async def get_by_id(self, entity_id: uuid.UUID) -> ModelType | None:
        return await self.session.get(self.model, entity_id)

    async def get_all(
        self,
        offset: int = 0,
        limit: int = 20,
        order_by: str = "created_at",
        descending: bool = True,
    ) -> list[ModelType]:
        col = getattr(self.model, order_by, None)
        if col is None:
            col = getattr(self.model, "created_at", self.model.id)

        stmt = select(self.model).offset(offset).limit(limit)
        stmt = stmt.order_by(col.desc() if descending else col.asc())

        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count(self) -> int:
        result = await self.session.execute(select(func.count(self.model.id)))
        return result.scalar_one()

    async def create(self, entity: ModelType) -> ModelType:
        self.session.add(entity)
        await self.session.flush()
        await self.session.refresh(entity)
        return entity

    async def update(self, entity: ModelType) -> ModelType:
        merged = await self.session.merge(entity)
        await self.session.flush()
        await self.session.refresh(merged)
        return merged

    async def delete(self, entity_id: uuid.UUID) -> bool:
        entity = await self.get_by_id(entity_id)
        if entity is None:
            return False
        await self.session.delete(entity)
        await self.session.flush()
        return True
