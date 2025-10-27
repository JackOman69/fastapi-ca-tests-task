from datetime import datetime
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.schemas.activity import ActivityDetail, ActivitySummary, ActivityTree
from app.schemas.building import BuildingCreate, BuildingDetail
from app.schemas.common import BoundingBox
from app.schemas.organization import OrganizationCreate, OrganizationDetail, OrganizationSummary


def test_building_create_valid():
    data = {
        "address": "Test Street, 1",
        "latitude": 55.7558,
        "longitude": 37.6173
    }
    building = BuildingCreate(**data)
    assert building.address == "Test Street, 1"
    assert building.latitude == 55.7558
    assert building.longitude == 37.6173


def test_building_create_invalid_latitude():
    with pytest.raises(ValidationError):
        BuildingCreate(address="Test", latitude=100.0, longitude=37.0)


def test_building_create_invalid_longitude():
    with pytest.raises(ValidationError):
        BuildingCreate(address="Test", latitude=55.0, longitude=200.0)


def test_building_detail():
    data = {
        "id": uuid4(),
        "address": "Test Street",
        "latitude": 55.7558,
        "longitude": 37.6173,
        "created_at": datetime.now(),
        "updated_at": datetime.now()
    }
    building = BuildingDetail(**data)
    assert building.address == "Test Street"


def test_activity_summary():
    data = {
        "id": uuid4(),
        "name": "Test Activity",
        "level": 1
    }
    activity = ActivitySummary(**data)
    assert activity.name == "Test Activity"
    assert activity.level == 1


def test_activity_tree():
    parent_id = uuid4()
    child_id = uuid4()

    child = ActivityTree(
        id=child_id,
        name="Child",
        level=2,
        parent_id=parent_id,
        children=[]
    )

    parent = ActivityTree(
        id=parent_id,
        name="Parent",
        level=1,
        parent_id=None,
        children=[child]
    )

    assert len(parent.children) == 1
    assert parent.children[0].name == "Child"


def test_activity_detail():
    data = {
        "id": uuid4(),
        "name": "Test Activity",
        "level": 2,
        "parent_id": uuid4(),
        "created_at": datetime.now(),
        "updated_at": datetime.now()
    }
    activity = ActivityDetail(**data)
    assert activity.name == "Test Activity"
    assert activity.parent_id is not None


def test_organization_create():
    data = {
        "name": "Test Organization",
        "building_id": uuid4(),
        "phone_numbers": ["+79991234567"],
        "activity_ids": [uuid4()]
    }
    org = OrganizationCreate(**data)
    assert org.name == "Test Organization"
    assert len(org.phone_numbers) == 1
    assert len(org.activity_ids) == 1


def test_organization_create_empty_name():
    with pytest.raises(ValidationError):
        OrganizationCreate(
            name="",
            building_id=uuid4(),
            phone_numbers=[],
            activity_ids=[]
        )


def test_organization_summary():
    data = {
        "id": uuid4(),
        "name": "Test Org",
        "building_id": uuid4()
    }
    org = OrganizationSummary(**data)
    assert org.name == "Test Org"


def test_organization_detail():
    data = {
        "id": uuid4(),
        "name": "Test Org",
        "building_id": uuid4(),
        "phone_numbers": ["+79991234567", "+79997654321"],
        "activities": [],
        "building": None,
        "created_at": datetime.now(),
        "updated_at": datetime.now()
    }
    org = OrganizationDetail(**data)
    assert len(org.phone_numbers) == 2


def test_bounding_box_valid():
    bbox = BoundingBox(
        lat_min=55.0,
        lat_max=56.0,
        lon_min=37.0,
        lon_max=38.0
    )
    assert bbox.lat_min == 55.0
    assert bbox.lat_max == 56.0


def test_bounding_box_invalid_latitude():
    with pytest.raises(ValidationError):
        BoundingBox(lat_min=100.0, lat_max=101.0, lon_min=37.0, lon_max=38.0)


def test_bounding_box_invalid_longitude():
    with pytest.raises(ValidationError):
        BoundingBox(lat_min=55.0, lat_max=56.0, lon_min=200.0, lon_max=201.0)


def test_bounding_box_min_greater_than_max():
    with pytest.raises(ValidationError):
        BoundingBox(lat_min=56.0, lat_max=55.0, lon_min=37.0, lon_max=38.0)
