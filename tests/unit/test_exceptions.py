from uuid import uuid4

from app.core.exceptions import (
    ActivityLevelExceededException,
    AppException,
    BadRequestException,
    ConflictException,
    InvalidGeospatialParametersException,
    NotFoundException,
    UnauthorizedException,
    ValidationException,
)


def test_app_exception():
    exc = AppException("Test error", 500)
    assert exc.message == "Test error"
    assert exc.status_code == 500
    assert str(exc) == "Test error"


def test_not_found_exception():
    resource_id = uuid4()
    exc = NotFoundException("Building", resource_id)
    assert exc.status_code == 404
    assert "Building" in exc.message
    assert str(resource_id) in exc.message
    assert exc.resource == "Building"
    assert exc.resource_id == resource_id


def test_validation_exception():
    exc = ValidationException("Invalid data")
    assert exc.status_code == 422
    assert exc.message == "Invalid data"


def test_unauthorized_exception():
    exc = UnauthorizedException()
    assert exc.status_code == 401
    assert "API Ключ" in exc.message


def test_unauthorized_exception_custom_message():
    exc = UnauthorizedException("Custom auth error")
    assert exc.message == "Custom auth error"


def test_conflict_exception():
    exc = ConflictException("Resource already exists")
    assert exc.status_code == 409
    assert exc.message == "Resource already exists"


def test_bad_request_exception():
    exc = BadRequestException("Bad request")
    assert exc.status_code == 400
    assert exc.message == "Bad request"


def test_activity_level_exceeded_exception():
    exc = ActivityLevelExceededException(3)
    assert exc.status_code == 422
    assert "3" in exc.message
    assert "вложенности" in exc.message


def test_invalid_geospatial_parameters_exception():
    exc = InvalidGeospatialParametersException()
    assert exc.status_code == 400
    assert "геопространственного" in exc.message


def test_invalid_geospatial_parameters_exception_custom():
    exc = InvalidGeospatialParametersException("Custom geo error")
    assert exc.message == "Custom geo error"


def test_exception_inheritance():
    assert issubclass(NotFoundException, AppException)
    assert issubclass(ValidationException, AppException)
    assert issubclass(UnauthorizedException, AppException)
    assert issubclass(ConflictException, AppException)
    assert issubclass(BadRequestException, AppException)
    assert issubclass(ActivityLevelExceededException, ValidationException)
    assert issubclass(InvalidGeospatialParametersException, BadRequestException)
