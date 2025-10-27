from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from app.core.exceptions import ActivityLevelExceededException, NotFoundException
from app.core.services.activity_service import ActivityService
from app.db.models.activity import Activity


@pytest.fixture
def mock_activity_repo():
    return AsyncMock()


@pytest.fixture
def activity_service(mock_activity_repo):
    return ActivityService(mock_activity_repo)


@pytest.fixture
def sample_activity():
    from datetime import datetime
    activity = Activity(name="Test Activity", level=1)
    activity.id = uuid4()
    activity.parent_id = None
    activity.created_at = datetime.now()
    activity.updated_at = datetime.now()
    return activity


@pytest.mark.asyncio
async def test_get_activity_by_id(activity_service, mock_activity_repo, sample_activity):
    mock_activity_repo.get_by_id.return_value = sample_activity

    result = await activity_service.get_by_id(sample_activity.id)

    assert result.id == sample_activity.id
    assert result.name == sample_activity.name
    mock_activity_repo.get_by_id.assert_called_once_with(sample_activity.id)


@pytest.mark.asyncio
async def test_get_activity_not_found(activity_service, mock_activity_repo):
    activity_id = uuid4()
    mock_activity_repo.get_by_id.return_value = None

    with pytest.raises(NotFoundException) as exc_info:
        await activity_service.get_by_id(activity_id)

    assert exc_info.value.resource == "Activity"


@pytest.mark.asyncio
async def test_get_tree(activity_service, mock_activity_repo):
    parent = Activity(name="Parent", level=1)
    parent.id = uuid4()
    parent.parent_id = None

    child = Activity(name="Child", level=2)
    child.id = uuid4()
    child.parent_id = parent.id

    mock_activity_repo.get_tree.return_value = [parent, child]

    result = await activity_service.get_tree()

    assert len(result) == 1
    assert result[0].name == "Parent"
    assert len(result[0].children) == 1
    assert result[0].children[0].name == "Child"


@pytest.mark.asyncio
async def test_validate_level_root(activity_service):
    result = await activity_service.validate_level(None)
    assert result == 1


@pytest.mark.asyncio
async def test_validate_level_with_parent(activity_service, mock_activity_repo):
    parent_id = uuid4()
    mock_activity_repo.get_level.return_value = 1

    result = await activity_service.validate_level(parent_id)

    assert result == 2


@pytest.mark.asyncio
async def test_validate_level_exceeds_max(activity_service, mock_activity_repo):
    parent_id = uuid4()
    mock_activity_repo.get_level.return_value = 3

    with pytest.raises(ActivityLevelExceededException):
        await activity_service.validate_level(parent_id)


@pytest.mark.asyncio
async def test_get_descendants(activity_service, mock_activity_repo, sample_activity):
    descendant_ids = [uuid4(), uuid4()]
    mock_activity_repo.get_by_id.return_value = sample_activity
    mock_activity_repo.get_descendants.return_value = descendant_ids

    result = await activity_service.get_descendants(sample_activity.id)

    assert result == descendant_ids


@pytest.mark.asyncio
async def test_get_root_activities(activity_service, mock_activity_repo, sample_activity):
    mock_activity_repo.get_root_activities.return_value = [sample_activity]

    result = await activity_service.get_root_activities()

    assert len(result) == 1
    assert result[0].name == sample_activity.name
