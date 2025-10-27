import asyncio
import os
from collections.abc import AsyncGenerator
from typing import Any
from uuid import UUID

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.config import settings
from app.db.base import Base
from app.db.models.activity import Activity
from app.db.models.building import Building
from app.db.models.organization import Organization
from app.db.models.phone import OrganizationPhone
from app.dependencies import get_db_session
from app.main import app

os.environ["TESTING"] = "true"

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
test_session_maker = async_sessionmaker(
    test_engine, class_=AsyncSession, expire_on_commit=False
)


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession]:
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with test_session_maker() as session:
        yield session
        await session.rollback()

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture(scope="function")
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient]:
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
def auth_headers() -> dict[str, str]:
    return {"X-API-Key": settings.API_KEY}


@pytest.fixture
async def sample_building(db_session: AsyncSession) -> dict[str, Any]:
    building = Building(
        address="Тестовая улица, 1", latitude=55.7558, longitude=37.6173
    )
    db_session.add(building)
    await db_session.commit()
    await db_session.refresh(building)

    return {
        "id": str(building.id),
        "address": building.address,
        "latitude": float(building.latitude),
        "longitude": float(building.longitude),
    }


@pytest.fixture
async def sample_activity(db_session: AsyncSession) -> dict[str, Any]:
    activity = Activity(name="Тестовая деятельность", level=1)
    db_session.add(activity)
    await db_session.commit()
    await db_session.refresh(activity)

    return {"id": str(activity.id), "name": activity.name, "level": activity.level}


@pytest.fixture
async def sample_organization(
    db_session: AsyncSession,
    sample_building: dict[str, Any],
    sample_activity: dict[str, Any],
) -> dict[str, Any]:
    org = Organization(
        name="Тестовая организация", building_id=UUID(sample_building["id"])
    )
    db_session.add(org)
    await db_session.flush()

    phone = OrganizationPhone(organization_id=org.id, phone_number="+79991234567")
    db_session.add(phone)
    await db_session.commit()
    await db_session.refresh(org)

    return {"id": str(org.id), "name": org.name, "building_id": sample_building["id"]}
