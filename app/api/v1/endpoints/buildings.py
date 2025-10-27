from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.api.middleware.auth import verify_api_key
from app.core.services.building_service import BuildingService
from app.dependencies import get_building_service
from app.schemas.building import BuildingDetail

router = APIRouter(
    prefix="/buildings",
    tags=["buildings"],
    dependencies=[Depends(verify_api_key)]
)


@router.get(
    "/",
    response_model=list[BuildingDetail],
    status_code=status.HTTP_200_OK,
    summary="Получить все здания",
    description="Получить список всех зданий с пагинацией"
)
async def get_buildings(
    limit: Annotated[int, Query(ge=1, le=1000)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
    service: Annotated[BuildingService, Depends(get_building_service)] = None
) -> list[BuildingDetail]:
    return await service.get_all(limit=limit, offset=offset)


@router.get(
    "/{building_id}",
    response_model=BuildingDetail,
    status_code=status.HTTP_200_OK,
    summary="Получить здание по ID",
    description="Получить детальную информацию о конкретном здании"
)
async def get_building(
    building_id: UUID,
    service: Annotated[BuildingService, Depends(get_building_service)] = None
) -> BuildingDetail:
    return await service.get_by_id(building_id)
