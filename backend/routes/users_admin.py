from typing import Annotated, Optional
from fastapi import APIRouter, Depends, Query
from core.security import require_roles
from schemas.auth import AdminUserCreate, TokenUser
from schemas.enums import UserRole
from schemas.pagination import PaginatedResponse
from schemas.user import UserResponse
from services import auth_service
from utils.pagination import calculate_total_pages
from utils.sorting import validate_sort_order

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/", response_model=PaginatedResponse[UserResponse])
async def list_users(
    _: Annotated[TokenUser, Depends(require_roles(UserRole.admin))],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort_by: Optional[str] = Query(None),
    sort_order: Optional[str] = Query("desc"),
):
    if not validate_sort_order(sort_order):
        sort_order = "desc"
    rows, total = await auth_service.list_users(page, page_size, sort_by, sort_order)
    items = [
        UserResponse(
            id=str(r["id"]),
            email=r["email"],
            full_name=r["full_name"],
            role=UserRole(r["role"]),
            is_active=r["is_active"],
            created_at=r["created_at"],
            updated_at=r["updated_at"],
        )
        for r in rows
    ]
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=calculate_total_pages(total, page_size),
    )


@router.post("/", response_model=UserResponse)
async def create_user(
    _: Annotated[TokenUser, Depends(require_roles(UserRole.admin))],
    data: AdminUserCreate,
):
    created = await auth_service.create_user_by_admin(data)
    row = await auth_service.get_user_row_by_id(created.id)
    assert row is not None
    return UserResponse(
        id=str(row["id"]),
        email=row["email"],
        full_name=row["full_name"],
        role=UserRole(row["role"]),
        is_active=row["is_active"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )
