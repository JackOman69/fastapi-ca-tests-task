from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.api.middleware.auth import verify_api_key
from app.core.services.organization_service import OrganizationService
from app.dependencies import get_organization_service
from app.schemas.common import BoundingBox
from app.schemas.organization import OrganizationDetail, OrganizationSummary

router = APIRouter(
    prefix="/organizations",
    tags=["organizations"],
    dependencies=[Depends(verify_api_key)]
)


@router.get(
    "/search",
    response_model=list[OrganizationSummary],
    status_code=status.HTTP_200_OK,
    summary="Поиск организаций по названию",
    description="Поиск организаций по названию с пагинацией"
)
async def search_organizations(
    q: Annotated[str, Query(min_length=1, description="Поисковый запрос")],
    limit: Annotated[int, Query(ge=1, le=1000)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
    service: Annotated[OrganizationService, Depends(get_organization_service)] = None
) -> list[OrganizationSummary]:
    return await service.search_by_name(q, limit, offset)


@router.get(
    "/nearby",
    response_model=list[OrganizationSummary],
    status_code=status.HTTP_200_OK,
    summary="Поиск организаций поблизости",
    description="Поиск организаций по местоположению используя радиус или ограничивающий прямоугольник"
)
async def search_organizations_nearby(
    lat: Annotated[float | None, Query(ge=-90, le=90, description="Широта")] = None,
    lon: Annotated[float | None, Query(ge=-180, le=180, description="Долгота")] = None,
    radius: Annotated[float | None, Query(gt=0, description="Радиус в метрах")] = None,
    lat_min: Annotated[float | None, Query(ge=-90, le=90)] = None,
    lat_max: Annotated[float | None, Query(ge=-90, le=90)] = None,
    lon_min: Annotated[float | None, Query(ge=-180, le=180)] = None,
    lon_max: Annotated[float | None, Query(ge=-180, le=180)] = None,
    service: Annotated[OrganizationService, Depends(get_organization_service)] = None
) -> list[OrganizationSummary]:
    bbox = None
    if all(x is not None for x in [lat_min, lat_max, lon_min, lon_max]):
        bbox = BoundingBox(
            lat_min=lat_min,
            lat_max=lat_max,
            lon_min=lon_min,
            lon_max=lon_max
        )

    return await service.search_nearby(lat=lat, lon=lon, radius=radius, bbox=bbox)


@router.get(
    "/by-building/{building_id}",
    response_model=list[OrganizationSummary],
    status_code=status.HTTP_200_OK,
    summary="Получить организации по зданию",
    description="Получить все организации в конкретном здании"
)
async def get_organizations_by_building(
    building_id: UUID,
    service: Annotated[OrganizationService, Depends(get_organization_service)] = None
) -> list[OrganizationSummary]:
    return await service.get_by_building(building_id)


@router.get(
    "/by-activity/{activity_id}",
    response_model=list[OrganizationSummary],
    status_code=status.HTTP_200_OK,
    summary="Получить организации по деятельности",
    description="Получить все организации с конкретной деятельностью"
)
async def get_organizations_by_activity(
    activity_id: UUID,
    service: Annotated[OrganizationService, Depends(get_organization_service)] = None
) -> list[OrganizationSummary]:
    return await service.get_by_activity(activity_id)


@router.get(
    "/{org_id}",
    response_model=OrganizationDetail,
    status_code=status.HTTP_200_OK,
    summary="Получить организацию по ID",
    description="Получить детальную информацию о конкретной организации"
)
async def get_organization(
    org_id: UUID,
    service: Annotated[OrganizationService, Depends(get_organization_service)] = None
) -> OrganizationDetail:
    return await service.get_by_id(org_id)
