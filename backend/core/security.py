import functools
import inspect
from typing import Callable, Optional
from fastapi import Depends, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from core.logger import logger
from utils.current_user import set_current_user

security_optional = HTTPBearer(auto_error=False)

MOCK_USER_TOKEN = {
    "hashSnils": "e1cee128188b77f382eec32ca80494e6",
    "fullName": "Тест",
}


async def verify_token(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security_optional),
) -> dict:
    """Текущий пользователь без внешнего IdP: заглушка для разработки."""
    if credentials and credentials.credentials:
        logger.debug("Authorization header передан, содержимое JWT не проверяется.")
    return MOCK_USER_TOKEN.copy()


async def get_current_user(decoded_token: dict = Security(verify_token)) -> dict:
    """Получение информации о текущем пользователе из токена."""
    full_name = decoded_token.get("fullName") or ""
    hsnils = decoded_token.get("hashSnils") or ""
    if full_name and hsnils:
        set_current_user(full_name, hsnils)
    return decoded_token


def IsAuthenticated(func: Callable) -> Callable:
    """Декоратор для защиты эндпоинтов авторизацией."""
    sig = inspect.signature(func)
    params = list(sig.parameters.values())

    has_decoded_token = any(p.name == "decoded_token" for p in params)

    if not has_decoded_token:
        params.append(
            inspect.Parameter(
                "decoded_token",
                inspect.Parameter.KEYWORD_ONLY,
                default=Depends(get_current_user),
                annotation=dict,
            )
        )
        new_sig = sig.replace(parameters=params)
    else:
        new_sig = sig

    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        decoded_token = None
        if has_decoded_token and "decoded_token" in kwargs:
            decoded_token = kwargs.get("decoded_token")
        elif not has_decoded_token and "decoded_token" in kwargs:
            decoded_token = kwargs.get("decoded_token")
            kwargs.pop("decoded_token", None)

        if decoded_token:
            full_name = decoded_token.get("fullName") or ""
            hsnils = decoded_token.get("hashSnils") or ""
            if full_name and hsnils:
                set_current_user(full_name, hsnils)

        return await func(*args, **kwargs)

    wrapper.__signature__ = new_sig
    return wrapper
