from uuid import UUID
from fastapi import APIRouter, status
from schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register/",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Регистрация (роль приёмщика)",
)
async def register(data: RegisterRequest) -> TokenResponse:
    user = await auth_service.register_user(data)
    token = auth_service.create_access_token(
        user_id=UUID(user.id),
        email=str(user.email),
        role=user.role,
        full_name=user.full_name,
    )
    return TokenResponse(access_token=token)


@router.post(
    "/login/",
    response_model=TokenResponse,
    summary="Вход и получение JWT",
)
async def login(data: LoginRequest) -> TokenResponse:
    token, _ = await auth_service.login_user(data)
    return TokenResponse(access_token=token)
