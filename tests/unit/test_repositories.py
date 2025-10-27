import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.activity import Activity
from app.db.models.building import Building
from app.db.models.organization import Organization
from app.db.repositories.activity_repository import ActivityRepository
from app.db.repositories.building_repository import BuildingRepository
from app.db.repositories.organization_repository import OrganizationRepository


@pytest.mark.asyncio
async def test_building_repository_get_by_id(db_session: AsyncSession):
    building = Building(address="Test", latitude=55.0, longitude=37.0)
    db_session.add(building)
    await db_session.commit()

    repo = BuildingRepository(db_session)
    result = await repo.get_by_id(building.id)

    assert result is not None
    assert result.id == building.id
    assert result.address == "Test"


@pytest.mark.asyncio
async def test_building_repository_get_all_with_pagination(db_session: AsyncSession):
    buildings = [
        Building(address=f"Test {i}", latitude=55.0 + i, longitude=37.0 + i)
        for i in range(5)
    ]
    db_session.add_all(buildings)
    await db_session.commit()

    repo = BuildingRepository(db_session)
    result = await repo.get_all_with_pagination(limit=3, offset=0)

    assert len(result) == 3


@pytest.mark.asyncio
async def test_activity_repository_get_tree(db_session: AsyncSession):
    parent = Activity(name="Parent", level=1)
    db_session.add(parent)
    await db_session.flush()

    child = Activity(name="Child", level=2, parent_id=parent.id)
    db_session.add(child)
    await db_session.commit()

    repo = ActivityRepository(db_session)
    result = await repo.get_tree()

    assert len(result) >= 2
    parent_found = any(a.name == "Parent" for a in result)
    child_found = any(a.name == "Child" for a in result)
    assert parent_found and child_found


@pytest.mark.asyncio
async def test_activity_repository_get_descendants(db_session: AsyncSession):
    parent = Activity(name="Parent", level=1)
    db_session.add(parent)
    await db_session.flush()

    child1 = Activity(name="Child1", level=2, parent_id=parent.id)
    db_session.add(child1)
    await db_session.flush()

    grandchild = Activity(name="Grandchild", level=3, parent_id=child1.id)
    db_session.add(grandchild)
    await db_session.commit()

    repo = ActivityRepository(db_session)
    descendants = await repo.get_descendants(parent.id)

    assert len(descendants) >= 2
    assert child1.id in descendants
    assert grandchild.id in descendants


@pytest.mark.asyncio
async def test_activity_repository_get_level(db_session: AsyncSession):
    activity = Activity(name="Test", level=2)
    db_session.add(activity)
    await db_session.commit()

    repo = ActivityRepository(db_session)
    level = await repo.get_level(activity.id)

    assert level == 2


@pytest.mark.asyncio
async def test_activity_repository_get_root_activities(db_session: AsyncSession):
    root1 = Activity(name="Root1", level=1)
    root2 = Activity(name="Root2", level=1)
    db_session.add_all([root1, root2])
    await db_session.flush()

    child = Activity(name="Child", level=2, parent_id=root1.id)
    db_session.add(child)
    await db_session.commit()

    repo = ActivityRepository(db_session)
    roots = await repo.get_root_activities()

    assert len(roots) >= 2
    root_names = [r.name for r in roots]
    assert "Root1" in root_names
    assert "Root2" in root_names
    assert "Child" not in root_names


@pytest.mark.asyncio
async def test_organization_repository_search_by_name(db_session: AsyncSession):
    building = Building(address="Test", latitude=55.0, longitude=37.0)
    db_session.add(building)
    await db_session.flush()

    org1 = Organization(name="Test Organization", building_id=building.id)
    org2 = Organization(name="Another Company", building_id=building.id)
    db_session.add_all([org1, org2])
    await db_session.commit()

    repo = OrganizationRepository(db_session)
    results = await repo.search_by_name("Test", limit=10, offset=0)

    assert len(results) >= 1
    assert any(org.name == "Test Organization" for org in results)


@pytest.mark.asyncio
async def test_organization_repository_get_by_building(db_session: AsyncSession):
    building = Building(address="Test", latitude=55.0, longitude=37.0)
    db_session.add(building)
    await db_session.flush()

    org1 = Organization(name="Org1", building_id=building.id)
    org2 = Organization(name="Org2", building_id=building.id)
    db_session.add_all([org1, org2])
    await db_session.commit()

    repo = OrganizationRepository(db_session)
    results = await repo.get_by_building(building.id)

    assert len(results) == 2


@pytest.mark.asyncio
async def test_organization_repository_get_by_activities(db_session: AsyncSession):
    building = Building(address="Test", latitude=55.0, longitude=37.0)
    activity = Activity(name="Test Activity", level=1)
    db_session.add_all([building, activity])
    await db_session.flush()

    org = Organization(name="Test Org", building_id=building.id)
    org.activities.append(activity)
    db_session.add(org)
    await db_session.commit()

    repo = OrganizationRepository(db_session)
    results = await repo.get_by_activities([activity.id])

    assert len(results) >= 1
    assert any(o.name == "Test Org" for o in results)


@pytest.mark.asyncio
async def test_organization_repository_search_nearby_radius(db_session: AsyncSession):
    building = Building(address="Moscow Center", latitude=55.7558, longitude=37.6173)
    db_session.add(building)
    await db_session.flush()

    org = Organization(name="Central Org", building_id=building.id)
    db_session.add(org)
    await db_session.commit()

    repo = OrganizationRepository(db_session)
    results = await repo.search_nearby_radius(55.7558, 37.6173, 1000)

    assert len(results) >= 1


@pytest.mark.asyncio
async def test_organization_repository_search_nearby_bbox(db_session: AsyncSession):
    building = Building(address="Test", latitude=55.7558, longitude=37.6173)
    db_session.add(building)
    await db_session.flush()

    org = Organization(name="Test Org", building_id=building.id)
    db_session.add(org)
    await db_session.commit()

    repo = OrganizationRepository(db_session)
    results = await repo.search_nearby_bbox(55.0, 56.0, 37.0, 38.0)

    assert len(results) >= 1
