from fastapi import APIRouter, Depends
from core.security import get_current_token_user
from schemas.auth import TokenUser
from schemas.user import UserResponse
from services.user_profile_service import build_user_response

router = APIRouter(prefix="/user", tags=["user"])


@router.get("/me/", response_model=UserResponse, summary="Текущий пользователь")
async def get_me(user: TokenUser = Depends(get_current_token_user)):
    return await build_user_response(user.id)
