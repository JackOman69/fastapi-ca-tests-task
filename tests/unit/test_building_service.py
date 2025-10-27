from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from app.core.exceptions import NotFoundException
from app.core.services.building_service import BuildingService
from app.db.models.building import Building


@pytest.fixture
def mock_building_repo():
    return AsyncMock()


@pytest.fixture
def building_service(mock_building_repo):
    return BuildingService(mock_building_repo)


@pytest.fixture
def sample_building():
    from datetime import datetime
    building = Building(
        address="Test Street, 1",
        latitude=55.7558,
        longitude=37.6173
    )
    building.id = uuid4()
    building.created_at = datetime.now()
    building.updated_at = datetime.now()
    return building


@pytest.mark.asyncio
async def test_get_all_buildings(building_service, mock_building_repo, sample_building):
    mock_building_repo.get_all_with_pagination.return_value = [sample_building]

    result = await building_service.get_all(limit=10, offset=0)

    assert len(result) == 1
    assert result[0].address == sample_building.address
    mock_building_repo.get_all_with_pagination.assert_called_once_with(limit=10, offset=0)


@pytest.mark.asyncio
async def test_get_building_by_id(building_service, mock_building_repo, sample_building):
    mock_building_repo.get_by_id.return_value = sample_building

    result = await building_service.get_by_id(sample_building.id)

    assert result.id == sample_building.id
    assert result.address == sample_building.address
    mock_building_repo.get_by_id.assert_called_once_with(sample_building.id)


@pytest.mark.asyncio
async def test_get_building_by_id_not_found(building_service, mock_building_repo):
    building_id = uuid4()
    mock_building_repo.get_by_id.return_value = None

    with pytest.raises(NotFoundException) as exc_info:
        await building_service.get_by_id(building_id)

    assert exc_info.value.resource == "Building"
    assert exc_info.value.resource_id == building_id


@pytest.mark.asyncio
async def test_exists_building(building_service, mock_building_repo, sample_building):
    mock_building_repo.get_by_id.return_value = sample_building

    result = await building_service.exists(sample_building.id)

    assert result is True


@pytest.mark.asyncio
async def test_not_exists_building(building_service, mock_building_repo):
    mock_building_repo.get_by_id.return_value = None

    result = await building_service.exists(uuid4())

    assert result is False
