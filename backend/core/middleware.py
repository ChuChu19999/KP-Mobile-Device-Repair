from fastapi import Request
from starlette.datastructures import Headers
from starlette.middleware.base import BaseHTTPMiddleware

from core.config import settings
from core.logger import logger

_SENSITIVE_HEADER_NAMES = frozenset(
    {
        "authorization",
        "cookie",
        "set-cookie",
        "proxy-authorization",
        "x-api-key",
    }
)


def _headers_for_log(headers: Headers) -> dict[str, str]:
    """Заголовки для лога без секретов (Bearer, cookies и т.д.)."""
    result: dict[str, str] = {}
    for raw_key, value in headers.items():
        key_lower = raw_key.lower()
        result[raw_key] = (
            "[redacted]" if key_lower in _SENSITIVE_HEADER_NAMES else value
        )
    return result


class LogHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        """Логирование заголовков HTTP запросов при включенной настройке LOG_HEADERS."""
        if settings.LOG_HEADERS:
            logger.info(f"Headers: {_headers_for_log(request.headers)}")
        response = await call_next(request)
        return response
