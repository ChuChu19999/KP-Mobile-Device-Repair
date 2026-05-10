"""Утилиты валидации параметров сортировки без привязки к ORM."""

from typing import Optional


def validate_sort_order(sort_order: Optional[str]) -> bool:
    """Проверка допустимого направления сортировки для query-параметров."""
    return sort_order is None or sort_order in ("asc", "desc")
