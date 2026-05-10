from datetime import date
from typing import Annotated, Optional
from fastapi import APIRouter, Depends, Query
from core.security import get_current_token_user, require_roles
from schemas.auth import TokenUser
from schemas.enums import RepairStatus, UserRole
from schemas.pagination import PaginatedResponse
from schemas.repair_order import (
    OrderLineCreate,
    RepairOrderCreate,
    RepairOrderDetailResponse,
    RepairOrderResponse,
    RepairOrderUpdate,
)
from services import orders_service
from utils.pagination import calculate_total_pages
from utils.sorting import validate_sort_order

router = APIRouter(prefix="/repair-orders", tags=["repair-orders"])


@router.get("/", response_model=PaginatedResponse[RepairOrderResponse])
async def list_orders(
    _: Annotated[TokenUser, Depends(get_current_token_user)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort_by: Optional[str] = Query(None),
    sort_order: Optional[str] = Query("desc"),
    status: Optional[RepairStatus] = Query(None),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    client_search: Optional[str] = Query(None),
    device_model: Optional[str] = Query(None),
):
    if not validate_sort_order(sort_order):
        sort_order = "desc"
    items, total = await orders_service.list_orders(
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
        status=status,
        date_from=date_from,
        date_to=date_to,
        client_search=client_search,
        device_model=device_model,
    )
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=calculate_total_pages(total, page_size),
    )


@router.post("/", response_model=RepairOrderResponse)
async def create_order(
    _: Annotated[TokenUser, Depends(require_roles(UserRole.admin, UserRole.reception))],
    data: RepairOrderCreate,
):
    return await orders_service.create_order(data)


@router.get("/{order_id}/", response_model=RepairOrderDetailResponse)
async def get_order_detail(
    _: Annotated[TokenUser, Depends(get_current_token_user)],
    order_id: str,
):
    return await orders_service.get_order_detail(order_id)


@router.patch("/{order_id}/", response_model=RepairOrderResponse)
async def update_order(
    _: Annotated[TokenUser, Depends(require_roles(UserRole.admin, UserRole.master))],
    order_id: str,
    data: RepairOrderUpdate,
):
    return await orders_service.update_order(order_id, data)


@router.delete("/{order_id}/", status_code=204)
async def delete_order(
    _: Annotated[TokenUser, Depends(require_roles(UserRole.admin))],
    order_id: str,
):
    await orders_service.delete_order(order_id)


@router.post("/{order_id}/lines/", response_model=RepairOrderDetailResponse)
async def add_order_line(
    _: Annotated[TokenUser, Depends(require_roles(UserRole.admin, UserRole.master))],
    order_id: str,
    data: OrderLineCreate,
):
    return await orders_service.add_order_line(order_id, data)


@router.delete("/{order_id}/lines/{line_id}/", status_code=204)
async def delete_order_line(
    _: Annotated[TokenUser, Depends(require_roles(UserRole.admin, UserRole.master))],
    order_id: str,
    line_id: str,
):
    await orders_service.delete_order_line(order_id, line_id)
