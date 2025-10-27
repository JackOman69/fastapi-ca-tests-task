from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class BuildingBase(BaseModel):
    address: str = Field(..., min_length=1, max_length=500, description="Адрес здания")
    latitude: float = Field(..., ge=-90, le=90, description="Широта")
    longitude: float = Field(..., ge=-180, le=180, description="Долгота")

    @field_validator('address')
    @classmethod
    def validate_address(cls, v: str) -> str:
        if not v.strip():
            raise ValueError('Адрес не может быть пустым')
        return v.strip()


class BuildingCreate(BuildingBase):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "address": "г. Москва, ул. Ленина 1, офис 3",
                "latitude": 55.7558,
                "longitude": 37.6173
            }
        }
    )


class BuildingSummary(BaseModel):
    id: UUID = Field(..., description="UUID здания")
    address: str = Field(..., description="Адрес здания")
    latitude: float = Field(..., description="Широта")
    longitude: float = Field(..., description="Долгота")

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "address": "г. Москва, ул. Ленина 1, офис 3",
                "latitude": 55.7558,
                "longitude": 37.6173
            }
        }
    )


class BuildingDetail(BuildingSummary):
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Дата создания")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Дата последнего обновления")

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "address": "г. Москва, ул. Ленина 1, офис 3",
                "latitude": 55.7558,
                "longitude": 37.6173,
                "created_at": "2024-01-01T12:00:00Z",
                "updated_at": "2024-01-01T12:00:00Z"
            }
        }
    )
