import math
from typing import Optional


def calculate_pagination(page: int, page_size: int) -> tuple[int, int]:
    """Вычисление offset и limit для LIMIT/OFFSET в SQL."""
    offset = (page - 1) * page_size
    return offset, page_size


def calculate_total_pages(total: int, page_size: Optional[int]) -> int:
    """Общее число страниц для UI и метаданных ответа."""
    if page_size is None or page_size == 0:
        return 1 if total > 0 else 0
    return math.ceil(total / page_size) if total > 0 else 0
