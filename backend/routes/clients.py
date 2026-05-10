from typing import Annotated, Optional
from fastapi import APIRouter, Depends, Query
from core.security import get_current_token_user, require_roles
from schemas.auth import TokenUser
from schemas.client import ClientCreate, ClientResponse, ClientUpdate
from schemas.enums import UserRole
from schemas.pagination import PaginatedResponse
from services import clients_service
from utils.pagination import calculate_total_pages
from utils.sorting import validate_sort_order

router = APIRouter(prefix="/clients", tags=["clients"])


@router.get("/", response_model=PaginatedResponse[ClientResponse])
async def list_clients(
    _: Annotated[TokenUser, Depends(get_current_token_user)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort_by: Optional[str] = Query(None),
    sort_order: Optional[str] = Query("desc"),
    search: Optional[str] = Query(None, description="ФИО, телефон или email"),
    phone: Optional[str] = Query(None),
):
    if not validate_sort_order(sort_order):
        sort_order = "desc"
    items, total = await clients_service.list_clients(
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
        search=search,
        phone_filter=phone,
    )
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=calculate_total_pages(total, page_size),
    )


@router.post("/", response_model=ClientResponse)
async def create_client(
    _: Annotated[TokenUser, Depends(require_roles(UserRole.admin, UserRole.reception))],
    data: ClientCreate,
):
    return await clients_service.create_client(data)


@router.get("/{client_id}/", response_model=ClientResponse)
async def get_client(
    _: Annotated[TokenUser, Depends(get_current_token_user)],
    client_id: str,
):
    return await clients_service.get_client(client_id)


@router.patch("/{client_id}/", response_model=ClientResponse)
async def update_client(
    _: Annotated[TokenUser, Depends(require_roles(UserRole.admin, UserRole.reception))],
    client_id: str,
    data: ClientUpdate,
):
    return await clients_service.update_client(client_id, data)


@router.delete("/{client_id}/", status_code=204)
async def delete_client(
    _: Annotated[TokenUser, Depends(require_roles(UserRole.admin, UserRole.reception))],
    client_id: str,
):
    await clients_service.delete_client(client_id)
