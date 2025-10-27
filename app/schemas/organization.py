from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.activity import ActivitySummary
from app.schemas.building import BuildingSummary


class PhoneNumber(BaseModel):
    """Схема номера телефона."""

    phone_number: str = Field(..., min_length=1, max_length=20, description="Номер телефона")

    @field_validator('phone_number')
    @classmethod
    def validate_phone_number(cls, v: str) -> str:
        """Валидация формата номера телефона."""
        import re
        if not re.match(r'^[0-9\-\+\(\) ]+$', v):
            raise ValueError('Неверный формат номера телефона')
        return v.strip()


class OrganizationBase(BaseModel):
    """Базовая схема организации."""

    name: str = Field(..., min_length=1, max_length=255, description="Название организации")
    building_id: UUID = Field(..., description="UUID здания")
    phone_numbers: list[str] = Field(default_factory=list, description="Номера телефонов")
    activity_ids: list[UUID] = Field(default_factory=list, description="UUID видов деятельности")

    @field_validator('name')
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Валидация названия."""
        if not v.strip():
            raise ValueError('Название не может быть пустым')
        return v.strip()

    @field_validator('phone_numbers')
    @classmethod
    def validate_phone_numbers(cls, v: list[str]) -> list[str]:
        """Валидация списка телефонов."""
        import re
        validated_phones = []
        for phone in v:
            phone = phone.strip()
            if phone and re.match(r'^[0-9\-\+\(\) ]+$', phone):
                validated_phones.append(phone)
            elif phone:  # Если номер не пустой, но невалидный
                raise ValueError(f'Неверный формат номера телефона: {phone}')
        return validated_phones


class OrganizationCreate(OrganizationBase):
    """Схема для создания организации."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "ООО Рога и Копыта",
                "building_id": "123e4567-e89b-12d3-a456-426614174000",
                "phone_numbers": ["2-222-222", "8-923-666-13-13"],
                "activity_ids": ["123e4567-e89b-12d3-a456-426614174001"]
            }
        }
    )


class OrganizationSummary(BaseModel):
    """Краткая информация об организации."""

    id: UUID = Field(..., description="UUID организации")
    name: str = Field(..., description="Название организации")
    building_id: UUID = Field(..., description="UUID здания")

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "name": "ООО Рога и Копыта",
                "building_id": "123e4567-e89b-12d3-a456-426614174001"
            }
        }
    )


class OrganizationDetail(OrganizationSummary):
    """Детальная информация об организации."""

    phone_numbers: list[str] = Field(default_factory=list, description="Номера телефонов")
    activities: list[ActivitySummary] = Field(default_factory=list, description="Виды деятельности")
    building: BuildingSummary | None = Field(None, description="Информация о здании")
    created_at: datetime = Field(..., description="Дата создания")
    updated_at: datetime = Field(..., description="Дата последнего обновления")

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "name": "ООО Рога и Копыта",
                "building_id": "123e4567-e89b-12d3-a456-426614174001",
                "phone_numbers": ["2-222-222", "8-923-666-13-13"],
                "activities": [
                    {
                        "id": "123e4567-e89b-12d3-a456-426614174002",
                        "name": "Молочная продукция",
                        "level": 2,
                        "parent_id": "123e4567-e89b-12d3-a456-426614174003"
                    }
                ],
                "building": {
                    "id": "123e4567-e89b-12d3-a456-426614174001",
                    "address": "г. Москва, ул. Ленина 1",
                    "latitude": 55.7558,
                    "longitude": 37.6173
                },
                "created_at": "2024-01-01T12:00:00Z",
                "updated_at": "2024-01-01T12:00:00Z"
            }
        }
    )


class OrganizationUpdate(BaseModel):
    """Схема для обновления организации."""

    name: str | None = Field(None, min_length=1, max_length=255, description="Название организации")
    building_id: UUID | None = Field(None, description="UUID здания")
    phone_numbers: list[str] | None = Field(None, description="Номера телефонов")
    activity_ids: list[UUID] | None = Field(None, description="UUID видов деятельности")

    @field_validator('name')
    @classmethod
    def validate_name(cls, v: str | None) -> str | None:
        """Валидация названия."""
        if v is not None and not v.strip():
            raise ValueError('Название не может быть пустым')
        return v.strip() if v else v

    @field_validator('phone_numbers')
    @classmethod
    def validate_phone_numbers(cls, v: list[str] | None) -> list[str] | None:
        """Валидация списка телефонов."""
        if v is None:
            return v

        import re
        validated_phones = []
        for phone in v:
            phone = phone.strip()
            if phone and re.match(r'^[0-9\-\+\(\) ]+$', phone):
                validated_phones.append(phone)
            elif phone:  # Если номер не пустой, но невалидный
                raise ValueError(f'Неверный формат номера телефона: {phone}')
        return validated_phones


class OrganizationSearchParams(BaseModel):
    """Параметры поиска организаций."""

    q: str | None = Field(None, min_length=1, description="Поисковый запрос по названию")
    building_id: UUID | None = Field(None, description="UUID здания")
    activity_id: UUID | None = Field(None, description="UUID вида деятельности")

    # Геопространственный поиск
    lat: float | None = Field(None, ge=-90, le=90, description="Широта центральной точки")  # noqa: F821
    lon: float | None = Field(None, ge=-180, le=180, description="Долгота центральной точки")
    radius: float | None = Field(None, gt=0, description="Радиус поиска в метрах")

    # Поиск по области
    lat_min: float | None = Field(None, ge=-90, le=90, description="Минимальная широта")
    lat_max: float | None = Field(None, ge=-90, le=90, description="Максимальная широта")
    lon_min: float | None = Field(None, ge=-180, le=180, description="Минимальная долгота")
    lon_max: float | None = Field(None, ge=-180, le=180, description="Максимальная долгота")

    # Пагинация
    limit: int = Field(default=100, ge=1, le=1000, description="Максимальное количество результатов")
    offset: int = Field(default=0, ge=0, description="Смещение для пагинации")
