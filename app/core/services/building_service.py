from uuid import UUID

from app.core.exceptions import NotFoundException
from app.db.repositories.building_repository import BuildingRepository
from app.schemas.building import BuildingCreate, BuildingDetail, BuildingSummary


class BuildingService:
    """Сервис для работы с зданиями"""

    def __init__(self, building_repo: BuildingRepository):
        self.building_repo = building_repo

    async def get_all(self, limit: int = 100, offset: int = 0) -> list[BuildingDetail]:
        """Получить все здания с пагинацией"""

        buildings = await self.building_repo.get_all_with_pagination(limit=limit, offset=offset)
        return [BuildingDetail.model_validate(building) for building in buildings]

    async def get_by_id(self, building_id: UUID) -> BuildingDetail:
        """Получить здание по ID"""

        building = await self.building_repo.get_by_id(building_id)
        if not building:
            raise NotFoundException("Building", building_id)

        return BuildingDetail.model_validate(building)

    async def create(self, building_data: BuildingCreate) -> BuildingDetail:
        """Создать новое здание"""

        building = await self.building_repo.create(
            address=building_data.address,
            latitude=building_data.latitude,
            longitude=building_data.longitude
        )
        return BuildingDetail.model_validate(building)

    async def get_summary_by_id(self, building_id: UUID) -> BuildingSummary:
        """Получить краткую информацию о здании по ID"""

        building = await self.building_repo.get_by_id(building_id)
        if not building:
            raise NotFoundException("Building", building_id)

        return BuildingSummary.model_validate(building)

    async def exists(self, building_id: UUID) -> bool:
        """Проверить существование здания"""

        building = await self.building_repo.get_by_id(building_id)
        return building is not None
