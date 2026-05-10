from fastapi import APIRouter, Request
from . import auth, clients, devices, orders, services_catalog, user, users_admin

api_router = APIRouter(prefix="/api")

api_router.include_router(auth.router)
api_router.include_router(user.router)
api_router.include_router(users_admin.router)
api_router.include_router(clients.router)
api_router.include_router(devices.router)
api_router.include_router(services_catalog.router)
api_router.include_router(orders.router)


@api_router.get("/")
async def root(request: Request):
    """Информация о доступных API эндпоинтах."""
    app = request.app
    endpoints = []
    for route in app.routes:
        if hasattr(route, "path") and hasattr(route, "methods"):
            path = route.path
            if path.startswith("/api"):
                for method in route.methods:
                    if method != "HEAD":
                        endpoints.append({"method": method, "path": path})
    return {
        "message": "Сервис ремонта мобильных устройств API",
        "endpoints": sorted(endpoints, key=lambda x: (x["path"], x["method"])),
        "total": len(endpoints),
    }


@api_router.get("/health/")
async def health():
    """Проверка состояния API."""
    return {"status": "ok"}
