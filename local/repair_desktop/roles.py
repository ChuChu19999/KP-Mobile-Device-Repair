"""Права доступа как во фронтенде (роль из сессии)."""


def session_role(app: object) -> str | None:
    u = getattr(app, "session_user", None)
    if not u:
        return None
    return u.get("role")


def can_edit_clients_devices(role: str | None) -> bool:
    return role in ("admin", "reception")


def can_create_order(role: str | None) -> bool:
    return role in ("admin", "reception")


def can_edit_order_workflow(role: str | None) -> bool:
    return role in ("admin", "master")


def is_admin(role: str | None) -> bool:
    return role == "admin"
