import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.common.exceptions import NotFoundException
from app.common.pagination import PaginationParams
from app.common.responses import MetaData
from app.core.events import event_bus
from app.domains.activities.models import Activity
from app.domains.activities.repository import ActivityRepository
from app.domains.activities.schemas import ActivityCreate, ActivityRead, ActivityUpdate


class ActivityService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = ActivityRepository(session)

    async def list_activities(self, pagination: PaginationParams) -> tuple[list[ActivityRead], MetaData]:
        async with self.session.begin():
            total = await self.repo.count()
            activities = await self.repo.get_all(offset=pagination.offset, limit=pagination.limit)
        items = [ActivityRead.model_validate(a) for a in activities]
        return items, pagination.meta(total)

    async def get_activity(self, activity_id: uuid.UUID) -> ActivityRead:
        async with self.session.begin():
            activity = await self.repo.get_by_id(activity_id)
        if not activity:
            raise NotFoundException(message=f"Activity {activity_id} not found")
        return ActivityRead.model_validate(activity)

    async def create_activity(self, data: ActivityCreate) -> ActivityRead:
        activity = Activity(name=data.name)
        async with self.session.begin():
            activity = await self.repo.create(activity)
        result = ActivityRead.model_validate(activity)
        await event_bus.emit("activity.created", result.model_dump(mode="json"))
        return result

    async def update_activity(self, activity_id: uuid.UUID, data: ActivityUpdate) -> ActivityRead:
        async with self.session.begin():
            activity = await self.repo.get_by_id(activity_id)
            if not activity:
                raise NotFoundException(message=f"Activity {activity_id} not found")
            if data.name is not None:
                activity.name = data.name
            activity = await self.repo.update(activity)
        return ActivityRead.model_validate(activity)

    async def delete_activity(self, activity_id: uuid.UUID) -> None:
        async with self.session.begin():
            deleted = await self.repo.delete(activity_id)
        if not deleted:
            raise NotFoundException(message=f"Activity {activity_id} not found")
        await event_bus.emit("activity.deleted", {"id": str(activity_id)})
