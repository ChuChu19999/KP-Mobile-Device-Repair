import asyncpg.exceptions
from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from core.config import settings
from core.logger import logger
from core.responses import ORJSONResponse


class BusinessLogicError(Exception):
    """Базовое исключение для ошибок бизнес-логики."""

    def __init__(self, message: str, status_code: int = status.HTTP_400_BAD_REQUEST):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class NotFoundError(BusinessLogicError):
    """Исключение для случаев, когда ресурс не найден."""

    def __init__(self, message: str):
        super().__init__(message, status_code=status.HTTP_404_NOT_FOUND)


class ValidationError(BusinessLogicError):
    """Исключение для ошибок валидации данных."""

    def __init__(self, message: str):
        super().__init__(message, status_code=status.HTTP_400_BAD_REQUEST)


class ConflictError(BusinessLogicError):
    """Исключение для конфликтов (дублирование, нарушение ограничений)."""

    def __init__(self, message: str):
        super().__init__(message, status_code=status.HTTP_409_CONFLICT)


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> ORJSONResponse:
    """Обработчик ошибок валидации с логированием."""
    logger.error(f"Ошибка валидации для {request.url.path}: {exc.errors()}")
    logger.error(
        f"Тело запроса: {await request.body() if hasattr(request, 'body') else 'N/A'}"
    )
    return ORJSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.errors(), "body": str(exc.body)},
    )


async def business_logic_exception_handler(
    request: Request, exc: BusinessLogicError
) -> ORJSONResponse:
    """Обработчик ошибок бизнес-логики."""
    logger.warning(f"Ошибка бизнес-логики для {request.url.path}: {exc.message}")
    return ORJSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message},
    )


async def unhandled_exception_handler(
    request: Request, exc: Exception
) -> ORJSONResponse:
    """Формирует JSON 500 вместо «сырого» traceback — иначе браузер часто видит только ошибку CORS."""
    if isinstance(exc, asyncpg.exceptions.UndefinedTableError):
        logger.error(
            "PostgreSQL: объект не найден для {} (проверьте schema.sql и POSTGRES_DB_SCHEMA): {}",
            request.url.path,
            exc,
        )
        detail = (
            "В базе нет нужной таблицы или схемы. Выполните "
            "`database/schema.sql` для базы из DATABASE_URL и убедитесь, что "
            f"POSTGRES_DB_SCHEMA совпадает со скриптом (сейчас: «{settings.POSTGRES_DB_SCHEMA or 'не задано'}»)."
        )
        return ORJSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": detail},
        )
    logger.exception(f"Необработанное исключение для {request.url.path}")
    detail_msg = "Внутренняя ошибка сервера."
    if settings.DEBUG:
        detail_msg = str(exc)
    return ORJSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": detail_msg},
    )
