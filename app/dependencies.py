from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.services.activity_service import ActivityService
from app.core.services.building_service import BuildingService
from app.core.services.organization_service import OrganizationService
from app.db.repositories.activity_repository import ActivityRepository
from app.db.repositories.building_repository import BuildingRepository
from app.db.repositories.organization_repository import OrganizationRepository
from app.db.session import async_session_maker


async def get_db_session() -> AsyncGenerator[AsyncSession]:
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def get_organization_service(
    session: Annotated[AsyncSession, Depends(get_db_session)]
) -> OrganizationService:
    org_repo = OrganizationRepository(session)
    building_repo = BuildingRepository(session)
    activity_repo = ActivityRepository(session)
    return OrganizationService(org_repo, building_repo, activity_repo)


async def get_building_service(
    session: Annotated[AsyncSession, Depends(get_db_session)]
) -> BuildingService:
    building_repo = BuildingRepository(session)
    return BuildingService(building_repo)


async def get_activity_service(
    session: Annotated[AsyncSession, Depends(get_db_session)]
) -> ActivityService:
    activity_repo = ActivityRepository(session)
    return ActivityService(activity_repo)
