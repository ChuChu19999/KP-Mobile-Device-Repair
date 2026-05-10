from enum import Enum


class UserRole(str, Enum):
    """Роли доступа в сервисе ремонта."""

    admin = "admin"
    master = "master"
    reception = "reception"


class RepairStatus(str, Enum):
    """Статусы заявки в производственном пайплайне."""

    accepted = "accepted"
    in_diagnostics = "in_diagnostics"
    in_repair = "in_repair"
    ready = "ready"
    issued = "issued"
