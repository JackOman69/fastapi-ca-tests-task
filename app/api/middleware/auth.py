from typing import Annotated

from fastapi import Header

from app.config import settings
from app.core.exceptions import UnauthorizedException


async def verify_api_key(
    x_api_key: Annotated[str, Header(alias="X-API-Key", description="Ключ аутентификации API")]
) -> str:
    if x_api_key != settings.API_KEY:
        raise UnauthorizedException()
    return x_api_key
