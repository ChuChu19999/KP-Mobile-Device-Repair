from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from core.config import settings
from core.database import close_db_pool, init_db_pool
from core.exceptions import (
    BusinessLogicError,
    business_logic_exception_handler,
    unhandled_exception_handler,
    validation_exception_handler,
)
from core.middleware import LogHeadersMiddleware
from core.responses import ORJSONResponse
from core.swagger import setup_swagger_ui
from routes import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Инициализация и закрытие пула PostgreSQL."""
    await init_db_pool()
    yield
    await close_db_pool()


app = FastAPI(
    title="Сервис ремонта мобильных устройств",
    description="Этап B: FastAPI + PostgreSQL (SQL без ORM)",
    version="1.0.0",
    docs_url=None,
    redoc_url=None,
    openapi_url="/api/openapi.json",
    default_response_class=ORJSONResponse,
    lifespan=lifespan,
)


def custom_openapi():
    """Кастомная генерация OpenAPI схемы с явным указанием версии и настройкой безопасности."""
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    openapi_schema["openapi"] = "3.0.2"
    openapi_schema.setdefault("components", {}).setdefault("securitySchemes", {})[
        "BearerAuth"
    ] = {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi

app.add_middleware(LogHeadersMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allowed_origins_list,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.cors_allow_methods_list,
    allow_headers=settings.cors_allow_headers_list,
)

app.include_router(api_router)

setup_swagger_ui(app)

app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(BusinessLogicError, business_logic_exception_handler)
app.add_exception_handler(Exception, unhandled_exception_handler)
