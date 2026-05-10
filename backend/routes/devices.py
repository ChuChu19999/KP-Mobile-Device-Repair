from typing import Annotated, Optional
from fastapi import APIRouter, Depends, Query
from core.security import get_current_token_user, require_roles
from schemas.auth import TokenUser
from schemas.device import DeviceCreate, DeviceResponse, DeviceUpdate
from schemas.enums import UserRole
from schemas.pagination import PaginatedResponse
from services import devices_service
from utils.pagination import calculate_total_pages
from utils.sorting import validate_sort_order

router = APIRouter(prefix="/devices", tags=["devices"])


@router.get("/", response_model=PaginatedResponse[DeviceResponse])
async def list_devices(
    _: Annotated[TokenUser, Depends(get_current_token_user)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort_by: Optional[str] = Query(None),
    sort_order: Optional[str] = Query("desc"),
    client_id: Optional[str] = Query(None),
    model_search: Optional[str] = Query(None, description="Фильтр по модели (ILIKE)"),
):
    if not validate_sort_order(sort_order):
        sort_order = "desc"
    items, total = await devices_service.list_devices(
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
        client_id=client_id,
        model_search=model_search,
    )
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=calculate_total_pages(total, page_size),
    )


@router.post("/", response_model=DeviceResponse)
async def create_device(
    _: Annotated[TokenUser, Depends(require_roles(UserRole.admin, UserRole.reception))],
    data: DeviceCreate,
):
    return await devices_service.create_device(data)


@router.get("/{device_id}/", response_model=DeviceResponse)
async def get_device(
    _: Annotated[TokenUser, Depends(get_current_token_user)],
    device_id: str,
):
    return await devices_service.get_device(device_id)


@router.patch("/{device_id}/", response_model=DeviceResponse)
async def update_device(
    _: Annotated[TokenUser, Depends(require_roles(UserRole.admin, UserRole.reception))],
    device_id: str,
    data: DeviceUpdate,
):
    return await devices_service.update_device(device_id, data)


@router.delete("/{device_id}/", status_code=204)
async def delete_device(
    _: Annotated[TokenUser, Depends(require_roles(UserRole.admin, UserRole.reception))],
    device_id: str,
):
    await devices_service.delete_device(device_id)
