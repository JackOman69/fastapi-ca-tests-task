from pydantic import BaseModel, Field, model_validator


class PaginationParams(BaseModel):
    limit: int = Field(default=100, ge=1, le=1000, description="Максимальное количество записей")
    offset: int = Field(default=0, ge=0, description="Пагинацмя")


class ErrorResponse(BaseModel):
    error: dict = Field(..., description="Информация об ошибке")

    model_config = {
        "json_schema_extra": {
            "example": {
                "error": {
                    "message": "Resource not found",
                    "type": "NotFoundException",
                    "path": "/api/v1/organizations/123",
                }
            }
        }
    }


class SuccessResponse(BaseModel):
    success: bool = Field(default=True, description="Успех")
    message: str | None = Field(None, description="Сообщение")


class BoundingBox(BaseModel):
    lat_min: float = Field(..., ge=-90, le=90, description="Минимальная широта")
    lat_max: float = Field(..., ge=-90, le=90, description="Максимальная широта")
    lon_min: float = Field(..., ge=-180, le=180, description="Минимальная долгота")
    lon_max: float = Field(..., ge=-180, le=180, description="Максимальная долгота")

    @model_validator(mode="after")
    def validate_bounds(self):
        if self.lat_min >= self.lat_max:
            raise ValueError("lat_min должно быть меньше lat_max")
        if self.lon_min >= self.lon_max:
            raise ValueError("lon_min должно быть меньше lon_max")
        return self


class GeospatialSearch(BaseModel):
    lat: float | None = Field(None, ge=-90, le=90, description="Широта центральной точки")
    lon: float | None = Field(None, ge=-180, le=180, description="Долгота центральной точки")
    radius: float | None = Field(None, gt=0, description="Радиус поиска в метрах")
    bbox: BoundingBox | None = Field(None, description="Прямоугольная область поиска")

    @model_validator(mode="after")
    def validate_search_params(self):
        has_radius = all([self.lat is not None, self.lon is not None, self.radius is not None])
        has_bbox = self.bbox is not None

        if not has_radius and not has_bbox:
            raise ValueError("Необходимо указать либо координаты с радиусом, либо прямоугольник")

        if has_radius and has_bbox:
            raise ValueError("Нельзя одновременно использовать поиск по радиусу и по области")

        return self
