from uuid import UUID


class AppException(Exception):
    def __init__(self, message: str, status_code: int = 500) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class NotFoundException(AppException):
    def __init__(self, resource: str, resource_id: UUID) -> None:
        message = f"{resource} с ID {resource_id} не найден"
        super().__init__(message, 404)
        self.resource = resource
        self.resource_id = resource_id


class ValidationException(AppException):
    def __init__(self, message: str) -> None:
        super().__init__(message, 422)


class UnauthorizedException(AppException):
    def __init__(self, message: str = "API Ключ отсутствует или некорректен") -> None:
        super().__init__(message, 401)


class ConflictException(AppException):
    def __init__(self, message: str) -> None:
        super().__init__(message, 409)


class BadRequestException(AppException):
    def __init__(self, message: str) -> None:
        super().__init__(message, 400)


class ActivityLevelExceededException(ValidationException):
    def __init__(self, max_level: int = 3) -> None:
        message = f"Превышение максимального уровня вложенности деятельности - {max_level}"
        super().__init__(message)


class InvalidGeospatialParametersException(BadRequestException):
    def __init__(self, message: str = "Некорректные параметры геопространственного поиска") -> None:
        super().__init__(message)
