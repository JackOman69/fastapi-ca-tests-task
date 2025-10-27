from uuid import uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.activity import Activity
from app.db.models.building import Building
from app.db.models.organization import Organization
from app.db.models.phone import OrganizationPhone


@pytest.mark.asyncio
async def test_building_model_creation(db_session: AsyncSession):
    building = Building(
        address="Test Address, 123",
        latitude=55.7558,
        longitude=37.6173
    )

    db_session.add(building)
    await db_session.commit()
    await db_session.refresh(building)

    assert building.id is not None
    assert building.address == "Test Address, 123"
    assert float(building.latitude) == 55.7558
    assert float(building.longitude) == 37.6173


@pytest.mark.asyncio
async def test_activity_model_creation(db_session: AsyncSession):
    activity = Activity(
        name="Test Activity",
        level=1
    )

    db_session.add(activity)
    await db_session.commit()
    await db_session.refresh(activity)

    assert activity.id is not None
    assert activity.name == "Test Activity"
    assert activity.level == 1
    assert activity.parent_id is None


@pytest.mark.asyncio
async def test_activity_hierarchy(db_session: AsyncSession):
    from sqlalchemy import select
    from sqlalchemy.orm import selectinload

    parent = Activity(name="Parent Activity", level=1)
    db_session.add(parent)
    await db_session.flush()

    child = Activity(name="Child Activity", level=2, parent_id=parent.id)
    db_session.add(child)
    await db_session.commit()

    result = await db_session.execute(
        select(Activity).where(Activity.id == parent.id).options(selectinload(Activity.children))
    )
    parent = result.scalar_one()

    assert child.parent_id == parent.id
    assert len(parent.children) == 1
    assert parent.children[0].id == child.id


@pytest.mark.asyncio
async def test_organization_model_creation(db_session: AsyncSession):
    building = Building(address="Test", latitude=55.0, longitude=37.0)
    db_session.add(building)
    await db_session.flush()

    org = Organization(name="Test Organization", building_id=building.id)
    db_session.add(org)
    await db_session.commit()
    await db_session.refresh(org)

    assert org.id is not None
    assert org.name == "Test Organization"
    assert org.building_id == building.id


@pytest.mark.asyncio
async def test_organization_with_phones(db_session: AsyncSession):
    from sqlalchemy import select
    from sqlalchemy.orm import selectinload

    building = Building(address="Test", latitude=55.0, longitude=37.0)
    db_session.add(building)
    await db_session.flush()

    org = Organization(name="Test Org", building_id=building.id)
    db_session.add(org)
    await db_session.flush()

    phone1 = OrganizationPhone(organization_id=org.id, phone_number="+79991234567")
    phone2 = OrganizationPhone(organization_id=org.id, phone_number="+79997654321")
    db_session.add_all([phone1, phone2])
    await db_session.commit()

    result = await db_session.execute(
        select(Organization).where(Organization.id == org.id).options(selectinload(Organization.phones))
    )
    org = result.scalar_one()

    assert len(org.phones) == 2
    phone_numbers = [p.phone_number for p in org.phones]
    assert "+79991234567" in phone_numbers
    assert "+79997654321" in phone_numbers


@pytest.mark.asyncio
async def test_organization_with_activities(db_session: AsyncSession):
    from sqlalchemy import select
    from sqlalchemy.orm import selectinload

    building = Building(address="Test", latitude=55.0, longitude=37.0)
    activity = Activity(name="Test Activity", level=1)
    db_session.add_all([building, activity])
    await db_session.flush()

    org = Organization(name="Test Org", building_id=building.id)
    org.activities.append(activity)
    db_session.add(org)
    await db_session.commit()

    result = await db_session.execute(
        select(Organization).where(Organization.id == org.id).options(selectinload(Organization.activities))
    )
    org = result.scalar_one()

    assert len(org.activities) == 1
    assert org.activities[0].name == "Test Activity"


@pytest.mark.asyncio
async def test_organization_cascade_delete_phones(db_session: AsyncSession):
    building = Building(address="Test", latitude=55.0, longitude=37.0)
    db_session.add(building)
    await db_session.flush()

    org = Organization(name="Test Org", building_id=building.id)
    db_session.add(org)
    await db_session.flush()

    phone = OrganizationPhone(organization_id=org.id, phone_number="+79991234567")
    db_session.add(phone)
    await db_session.commit()

    org_id = org.id
    await db_session.delete(org)
    await db_session.commit()

    from sqlalchemy import select
    result = await db_session.execute(
        select(OrganizationPhone).where(OrganizationPhone.organization_id == org_id)
    )
    phones = result.scalars().all()
    assert len(phones) == 0


@pytest.mark.asyncio
async def test_building_repr():
    building = Building(address="Test Address", latitude=55.0, longitude=37.0)
    building.id = uuid4()
    repr_str = repr(building)
    assert "Building" in repr_str
    assert "Test Address" in repr_str


@pytest.mark.asyncio
async def test_activity_repr():
    activity = Activity(name="Test Activity", level=1)
    activity.id = uuid4()
    repr_str = repr(activity)
    assert "Activity" in repr_str
    assert "Test Activity" in repr_str


@pytest.mark.asyncio
async def test_organization_repr():
    org = Organization(name="Test Org", building_id=uuid4())
    org.id = uuid4()
    repr_str = repr(org)
    assert "Organization" in repr_str
    assert "Test Org" in repr_str
