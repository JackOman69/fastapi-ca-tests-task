from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from app.core.exceptions import InvalidGeospatialParametersException, NotFoundException
from app.core.services.organization_service import OrganizationService
from app.db.models.activity import Activity
from app.db.models.building import Building
from app.db.models.organization import Organization
from app.schemas.common import BoundingBox


@pytest.fixture
def mock_org_repo():
    return AsyncMock()


@pytest.fixture
def mock_building_repo():
    return AsyncMock()


@pytest.fixture
def mock_activity_repo():
    return AsyncMock()


@pytest.fixture
def organization_service(mock_org_repo, mock_building_repo, mock_activity_repo):
    return OrganizationService(mock_org_repo, mock_building_repo, mock_activity_repo)


@pytest.fixture
def sample_organization():
    from datetime import datetime
    org = Organization(name="Test Org", building_id=uuid4())
    org.id = uuid4()
    org.phones = []
    org.activities = []
    org.building = Building(address="Test", latitude=55.0, longitude=37.0)
    org.building.id = uuid4()
    org.created_at = datetime.now()
    org.updated_at = datetime.now()
    return org


@pytest.mark.asyncio
async def test_get_organization_by_id(
    organization_service,
    mock_org_repo,
    sample_organization
):
    mock_org_repo.get_by_id_with_relations.return_value = sample_organization

    result = await organization_service.get_by_id(sample_organization.id)

    assert result.id == sample_organization.id
    assert result.name == sample_organization.name
    mock_org_repo.get_by_id_with_relations.assert_called_once_with(sample_organization.id)


@pytest.mark.asyncio
async def test_get_organization_not_found(organization_service, mock_org_repo):
    org_id = uuid4()
    mock_org_repo.get_by_id_with_relations.return_value = None

    with pytest.raises(NotFoundException) as exc_info:
        await organization_service.get_by_id(org_id)

    assert exc_info.value.resource == "Organization"


@pytest.mark.asyncio
async def test_search_by_name(organization_service, mock_org_repo, sample_organization):
    mock_org_repo.search_by_name.return_value = [sample_organization]

    result = await organization_service.search_by_name("Test", limit=10, offset=0)

    assert len(result) == 1
    assert result[0].name == sample_organization.name
    mock_org_repo.search_by_name.assert_called_once_with("Test", 10, 0)


@pytest.mark.asyncio
async def test_get_by_building(
    organization_service,
    mock_org_repo,
    mock_building_repo,
    sample_organization
):
    building_id = uuid4()
    building = Building(address="Test", latitude=55.0, longitude=37.0)
    building.id = building_id

    mock_building_repo.get_by_id.return_value = building
    mock_org_repo.get_by_building.return_value = [sample_organization]

    result = await organization_service.get_by_building(building_id)

    assert len(result) == 1
    mock_building_repo.get_by_id.assert_called_once_with(building_id)


@pytest.mark.asyncio
async def test_get_by_building_not_found(
    organization_service,
    mock_building_repo
):
    building_id = uuid4()
    mock_building_repo.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        await organization_service.get_by_building(building_id)


@pytest.mark.asyncio
async def test_get_by_activity(
    organization_service,
    mock_org_repo,
    mock_activity_repo,
    sample_organization
):
    activity_id = uuid4()
    activity = Activity(name="Test", level=1)
    activity.id = activity_id

    mock_activity_repo.get_by_id.return_value = activity
    mock_activity_repo.get_descendants.return_value = []
    mock_org_repo.get_by_activities.return_value = [sample_organization]

    result = await organization_service.get_by_activity(activity_id)

    assert len(result) == 1
    mock_activity_repo.get_descendants.assert_called_once_with(activity_id)


@pytest.mark.asyncio
async def test_search_nearby_radius(
    organization_service,
    mock_org_repo,
    sample_organization
):
    mock_org_repo.search_nearby_radius.return_value = [sample_organization]

    result = await organization_service.search_nearby(
        lat=55.7558,
        lon=37.6173,
        radius=1000
    )

    assert len(result) == 1
    mock_org_repo.search_nearby_radius.assert_called_once_with(55.7558, 37.6173, 1000)


@pytest.mark.asyncio
async def test_search_nearby_bbox(
    organization_service,
    mock_org_repo,
    sample_organization
):
    bbox = BoundingBox(lat_min=55.0, lat_max=56.0, lon_min=37.0, lon_max=38.0)
    mock_org_repo.search_nearby_bbox.return_value = [sample_organization]

    result = await organization_service.search_nearby(bbox=bbox)

    assert len(result) == 1
    mock_org_repo.search_nearby_bbox.assert_called_once_with(55.0, 56.0, 37.0, 38.0)


@pytest.mark.asyncio
async def test_search_nearby_no_params(organization_service):
    with pytest.raises(InvalidGeospatialParametersException):
        await organization_service.search_nearby()


@pytest.mark.asyncio
async def test_search_nearby_both_params(organization_service):
    bbox = BoundingBox(lat_min=55.0, lat_max=56.0, lon_min=37.0, lon_max=38.0)

    with pytest.raises(InvalidGeospatialParametersException):
        await organization_service.search_nearby(
            lat=55.7558,
            lon=37.6173,
            radius=1000,
            bbox=bbox
        )
