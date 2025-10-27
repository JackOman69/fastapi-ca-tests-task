import os
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from app.db.models.activity import Activity
from app.db.models.building import Building
from app.db.models.organization import Organization
from app.db.repositories.base import BaseRepository

USE_POSTGIS = not os.getenv("TESTING", "false").lower() == "true"

if USE_POSTGIS:
    try:
        from geoalchemy2.functions import ST_DWithin, ST_MakePoint, ST_SetSRID
    except ImportError:
        USE_POSTGIS = False


class OrganizationRepository(BaseRepository[Organization]):
    def __init__(self, session: AsyncSession):
        super().__init__(session, Organization)

    async def get_by_id_with_relations(self, org_id: UUID) -> Organization:
        stmt = (
            select(Organization)
            .options(
                selectinload(Organization.phones),
                selectinload(Organization.activities),
                joinedload(Organization.building),
            )
            .where(Organization.id == org_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def search_by_name(
        self, query: str, limit: int = 100, offset: int = 0
    ) -> list[Organization]:
        stmt = (
            select(Organization)
            .where(Organization.name.ilike(f"%{query}%"))
            .limit(limit)
            .offset(offset)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_building(self, building_id: UUID) -> list[Organization]:
        stmt = (
            select(Organization)
            .where(Organization.building_id == building_id)
            .options(
                selectinload(Organization.phones), selectinload(Organization.activities)
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_activities(self, activity_ids: list[UUID]) -> list[Organization]:
        if not activity_ids:
            return []

        stmt = (
            select(Organization)
            .join(Organization.activities)
            .where(Activity.id.in_(activity_ids))
            .options(
                selectinload(Organization.phones),
                selectinload(Organization.activities),
                joinedload(Organization.building),
            )
            .distinct()
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def search_nearby_radius(
        self, lat: float, lon: float, radius: float
    ) -> list[Organization]:
        if not USE_POSTGIS:
            return await self.search_nearby_bbox(
                lat - 0.01, lat + 0.01, lon - 0.01, lon + 0.01
            )

        point = ST_SetSRID(ST_MakePoint(lon, lat), 4326)

        stmt = (
            select(Organization)
            .join(Building)
            .where(ST_DWithin(Building.location, point, radius))
            .options(
                selectinload(Organization.phones),
                selectinload(Organization.activities),
                joinedload(Organization.building),
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def search_nearby_bbox(
        self, lat_min: float, lat_max: float, lon_min: float, lon_max: float
    ) -> list[Organization]:
        stmt = (
            select(Organization)
            .join(Building)
            .where(
                Building.latitude.between(lat_min, lat_max),
                Building.longitude.between(lon_min, lon_max),
            )
            .options(
                selectinload(Organization.phones),
                selectinload(Organization.activities),
                joinedload(Organization.building),
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_all_with_relations(
        self, limit: int = 100, offset: int = 0
    ) -> list[Organization]:
        stmt = (
            select(Organization)
            .options(
                selectinload(Organization.phones),
                selectinload(Organization.activities),
                joinedload(Organization.building),
            )
            .limit(limit)
            .offset(offset)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
