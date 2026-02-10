from sqlalchemy.ext.asyncio import AsyncSession

from app.common.base_repository import BaseRepository
from app.domains.activities.models import Activity


class ActivityRepository(BaseRepository[Activity]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Activity, session)

    # Add domain-specific queries below, e.g.:
    # async def get_by_name(self, name: str) -> Activity | None:
    #     result = await self.session.execute(
    #         select(Activity).where(Activity.name == name)
    #     )
    #     return result.scalar_one_or_none()
