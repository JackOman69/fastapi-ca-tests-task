from uuid import UUID

from app.core.exceptions import InvalidGeospatialParametersException, NotFoundException
from app.db.repositories.activity_repository import ActivityRepository
from app.db.repositories.building_repository import BuildingRepository
from app.db.repositories.organization_repository import OrganizationRepository
from app.schemas.activity import ActivitySummary
from app.schemas.building import BuildingSummary
from app.schemas.common import BoundingBox
from app.schemas.organization import (
    OrganizationCreate,
    OrganizationDetail,
    OrganizationSummary,
)


class OrganizationService:
    """Сервис для работы с организациями"""

    def __init__(
        self,
        org_repo: OrganizationRepository,
        building_repo: BuildingRepository,
        activity_repo: ActivityRepository
    ):
        self.org_repo = org_repo
        self.building_repo = building_repo
        self.activity_repo = activity_repo

    async def get_by_id(self, org_id: UUID) -> OrganizationDetail:
        """Получить организацию по ID с полной информацией"""

        org = await self.org_repo.get_by_id_with_relations(org_id)
        if not org:
            raise NotFoundException("Organization", org_id)

        phone_numbers = [phone.phone_number for phone in org.phones]
        activities = [ActivitySummary.model_validate(activity) for activity in org.activities]
        building = BuildingSummary.model_validate(org.building) if org.building else None

        return OrganizationDetail(
            id=org.id,
            name=org.name,
            building_id=org.building_id,
            phone_numbers=phone_numbers,
            activities=activities,
            building=building,
            created_at=org.created_at,
            updated_at=org.updated_at
        )

    async def search_by_name(
        self,
        query: str,
        limit: int = 100,
        offset: int = 0
    ) -> list[OrganizationSummary]:
        """Поиск организаций по названию"""

        organizations = await self.org_repo.search_by_name(query, limit, offset)
        return [OrganizationSummary.model_validate(org) for org in organizations]

    async def get_by_building(self, building_id: UUID) -> list[OrganizationSummary]:
        """Получить организации в здании"""

        building = await self.building_repo.get_by_id(building_id)
        if not building:
            raise NotFoundException("Building", building_id)

        organizations = await self.org_repo.get_by_building(building_id)
        return [OrganizationSummary.model_validate(org) for org in organizations]

    async def get_by_activity(self, activity_id: UUID) -> list[OrganizationSummary]:
        """Получить организации по виду деятельности с учетом иерархии"""

        activity = await self.activity_repo.get_by_id(activity_id)
        if not activity:
            raise NotFoundException("Activity", activity_id)

        descendant_ids = await self.activity_repo.get_descendants(activity_id)
        all_activity_ids = [activity_id] + descendant_ids

        organizations = await self.org_repo.get_by_activities(all_activity_ids)
        return [OrganizationSummary.model_validate(org) for org in organizations]

    async def search_nearby(
        self,
        lat: float | None = None,
        lon: float | None = None,
        radius: float | None = None,
        bbox: BoundingBox | None = None
    ) -> list[OrganizationSummary]:
        """Геопространственный поиск организаций"""

        has_radius_params = all([lat is not None, lon is not None, radius is not None])
        has_bbox = bbox is not None

        if not has_radius_params and not has_bbox:
            raise InvalidGeospatialParametersException(
                "Необходимо указать либо координаты с радиусом, либо bounding box"
            )

        if has_radius_params and has_bbox:
            raise InvalidGeospatialParametersException(
                "Нельзя одновременно использовать поиск по радиусу и по области"
            )

        if has_radius_params:
            organizations = await self.org_repo.search_nearby_radius(lat, lon, radius)
        else:
            organizations = await self.org_repo.search_nearby_bbox(
                bbox.lat_min, bbox.lat_max, bbox.lon_min, bbox.lon_max
            )

        return [OrganizationSummary.model_validate(org) for org in organizations]

    async def create(self, org_data: OrganizationCreate) -> OrganizationDetail:
        """Создать новую организацию"""

        building = await self.building_repo.get_by_id(org_data.building_id)
        if not building:
            raise NotFoundException("Building", org_data.building_id)

        for activity_id in org_data.activity_ids:
            activity = await self.activity_repo.get_by_id(activity_id)
            if not activity:
                raise NotFoundException("Activity", activity_id)

        org = await self.org_repo.create(
            name=org_data.name,
            building_id=org_data.building_id
        )

        return await self.get_by_id(org.id)
