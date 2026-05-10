"""Строка почты для админа: допускает локальные домены (.local), которые режет стандартный EmailStr."""

from typing import Annotated
from pydantic import AfterValidator


def normalize_lab_email(value: str) -> str:
    """Нормализация и проверка адреса вида local-part@domain (в т.ч. repair.local для seed)."""
    s = value.strip().lower()
    if len(s) > 320:
        raise ValueError("Некорректный email: слишком длинная строка.")
    if s.count("@") != 1:
        raise ValueError("Некорректный email.")
    local, domain = s.split("@", 1)
    if not local or not domain:
        raise ValueError("Некорректный email.")
    if len(local) > 64 or len(domain) > 255:
        raise ValueError("Некорректный email.")
    if "." not in domain:
        raise ValueError(
            "Некорректный email: укажите домен с точкой (например repair.local)."
        )
    return s


LabEmailStr = Annotated[str, AfterValidator(normalize_lab_email)]
