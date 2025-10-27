from datetime import datetime
from typing import ForwardRef
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ActivityBase(BaseModel):
    name: str = Field(
        ..., min_length=1, max_length=255, description="Название вида деятельности"
    )
    parent_id: UUID | None = Field(
        None, description="UUID родительского вида деятельности"
    )

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Название не может быть пустым")
        return v.strip()


class ActivityCreate(ActivityBase):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Молочная продукция",
                "parent_id": "123e4567-e89b-12d3-a456-426614174000",
            }
        }
    )


class ActivitySummary(BaseModel):
    id: UUID = Field(..., description="UUID вида деятельности")
    name: str = Field(..., description="Название")
    level: int = Field(..., ge=1, le=3, description="Уровень в иерархии (1-3)")
    parent_id: UUID | None = Field(
        None, description="UUID родительского вида деятельности"
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "name": "Молочная продукция",
                "level": 2,
                "parent_id": "123e4567-e89b-12d3-a456-426614174001",
            }
        },
    )

ActivityTreeRef = ForwardRef("ActivityTree")


class ActivityTree(ActivitySummary):
    children: list[ActivityTreeRef] = Field(
        default_factory=list, description="Дочерние виды деятельности"
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "name": "Еда",
                "level": 1,
                "parent_id": None,
                "children": [
                    {
                        "id": "123e4567-e89b-12d3-a456-426614174001",
                        "name": "Молочная продукция",
                        "level": 2,
                        "parent_id": "123e4567-e89b-12d3-a456-426614174000",
                        "children": [],
                    }
                ],
            }
        },
    )


class ActivityDetail(ActivitySummary):
    created_at: datetime = Field(..., description="Дата создания")
    updated_at: datetime = Field(..., description="Дата последнего обновления")

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "name": "Молочная продукция",
                "level": 2,
                "parent_id": "123e4567-e89b-12d3-a456-426614174001",
                "created_at": "2024-01-01T12:00:00Z",
                "updated_at": "2024-01-01T12:00:00Z",
            }
        },
    )

ActivityTree.model_rebuild()
