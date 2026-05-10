from typing import Annotated, Optional
from fastapi import APIRouter, Depends, Query
from core.security import get_current_token_user, require_roles
from schemas.auth import TokenUser
from schemas.enums import UserRole
from schemas.pagination import PaginatedResponse
from schemas.service_catalog import ServiceCreate, ServiceResponse, ServiceUpdate
from services import services_catalog_service
from utils.pagination import calculate_total_pages
from utils.sorting import validate_sort_order

router = APIRouter(prefix="/services", tags=["services"])


@router.get("/", response_model=PaginatedResponse[ServiceResponse])
async def list_services(
    _: Annotated[TokenUser, Depends(get_current_token_user)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort_by: Optional[str] = Query(None),
    sort_order: Optional[str] = Query("asc"),
    name_search: Optional[str] = Query(None),
):
    if not validate_sort_order(sort_order):
        sort_order = "asc"
    items, total = await services_catalog_service.list_services(
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
        name_search=name_search,
    )
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=calculate_total_pages(total, page_size),
    )


@router.post("/", response_model=ServiceResponse)
async def create_service(
    _: Annotated[TokenUser, Depends(require_roles(UserRole.admin))],
    data: ServiceCreate,
):
    return await services_catalog_service.create_service(data)


@router.get("/{service_id}/", response_model=ServiceResponse)
async def get_service(
    _: Annotated[TokenUser, Depends(get_current_token_user)],
    service_id: str,
):
    return await services_catalog_service.get_service(service_id)


@router.patch("/{service_id}/", response_model=ServiceResponse)
async def update_service(
    _: Annotated[TokenUser, Depends(require_roles(UserRole.admin))],
    service_id: str,
    data: ServiceUpdate,
):
    return await services_catalog_service.update_service(service_id, data)


@router.delete("/{service_id}/", status_code=204)
async def delete_service(
    _: Annotated[TokenUser, Depends(require_roles(UserRole.admin))],
    service_id: str,
):
    await services_catalog_service.delete_service(service_id)
