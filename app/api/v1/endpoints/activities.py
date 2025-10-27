from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.api.middleware.auth import verify_api_key
from app.core.services.activity_service import ActivityService
from app.dependencies import get_activity_service
from app.schemas.activity import ActivityDetail, ActivityTree

router = APIRouter(
    prefix="/activities",
    tags=["activities"],
    dependencies=[Depends(verify_api_key)]
)


@router.get(
    "/",
    response_model=list[ActivityTree],
    status_code=status.HTTP_200_OK,
    summary="Получить дерево деятельностей",
    description="Получить иерархическое дерево всех деятельностей"
)
async def get_activities_tree(
    service: Annotated[ActivityService, Depends(get_activity_service)] = None
) -> list[ActivityTree]:
    return await service.get_tree()


@router.get(
    "/{activity_id}",
    response_model=ActivityDetail,
    status_code=status.HTTP_200_OK,
    summary="Получить деятельность по ID",
    description="Получить детальную информацию о конкретной деятельности"
)
async def get_activity(
    activity_id: UUID,
    service: Annotated[ActivityService, Depends(get_activity_service)] = None
) -> ActivityDetail:
    return await service.get_by_id(activity_id)
