from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.building import Building
from app.db.repositories.base import BaseRepository


class BuildingRepository(BaseRepository[Building]):
    """Репозиторий для работы с зданиями"""

    def __init__(self, session: AsyncSession):
        super().__init__(session, Building)

    async def get_all_with_pagination(
        self,
        limit: int = 100,
        offset: int = 0
    ) -> list[Building]:
        return await self.get_all(limit=limit, offset=offset)
