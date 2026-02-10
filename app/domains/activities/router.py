import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_db
from app.common.pagination import PaginationParams
from app.common.responses import success_response
from app.domains.activities.schemas import ActivityCreate, ActivityUpdate
from app.domains.activities.service import ActivityService

router = APIRouter(prefix="/activities", tags=["Activities"])


@router.get("")
async def list_activities(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    service = ActivityService(db)
    pagination = PaginationParams(page=page, per_page=per_page)
    items, meta = await service.list_activities(pagination)
    return success_response(data=[item.model_dump(mode="json") for item in items], meta=meta)


@router.get("/{activity_id}")
async def get_activity(
    activity_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    service = ActivityService(db)
    item = await service.get_activity(activity_id)
    return success_response(data=item.model_dump(mode="json"))


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_activity(
    body: ActivityCreate,
    db: AsyncSession = Depends(get_db),
):
    service = ActivityService(db)
    item = await service.create_activity(body)
    return success_response(
        data=item.model_dump(mode="json"),
        message="Activity created successfully",
        code="CREATED",
    )


@router.patch("/{activity_id}")
async def update_activity(
    activity_id: uuid.UUID,
    body: ActivityUpdate,
    db: AsyncSession = Depends(get_db),
):
    service = ActivityService(db)
    item = await service.update_activity(activity_id, body)
    return success_response(data=item.model_dump(mode="json"), message="Activity updated")


@router.delete("/{activity_id}", status_code=status.HTTP_200_OK)
async def delete_activity(
    activity_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    service = ActivityService(db)
    await service.delete_activity(activity_id)
    return success_response(message="Activity deleted")
