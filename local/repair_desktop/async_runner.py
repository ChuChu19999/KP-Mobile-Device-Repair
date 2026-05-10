"""Запуск asyncpg из синхронного tkinter: отдельный поток с event loop."""

from __future__ import annotations
import asyncio
import threading
from typing import Any, Coroutine, TypeVar

T = TypeVar("T")

_loop: asyncio.AbstractEventLoop | None = None
_loop_thread: threading.Thread | None = None
_loop_lock = threading.Lock()


def ensure_loop() -> asyncio.AbstractEventLoop:
    global _loop, _loop_thread
    with _loop_lock:
        if _loop is not None:
            return _loop
        ready = threading.Event()

        def runner() -> None:
            global _loop
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            _loop = loop
            ready.set()
            loop.run_forever()

        _loop_thread = threading.Thread(target=runner, daemon=True, name="asyncpg-loop")
        _loop_thread.start()
        if not ready.wait(timeout=15.0):
            raise RuntimeError("Не удалось запустить event loop для БД.")
        assert _loop is not None
        return _loop


def run_async(coro: Coroutine[Any, Any, T], *, timeout: float = 120.0) -> T:
    loop = ensure_loop()
    fut = asyncio.run_coroutine_threadsafe(coro, loop)
    return fut.result(timeout=timeout)


def schedule_async(coro: Coroutine[Any, Any, Any]) -> None:
    loop = ensure_loop()
    asyncio.run_coroutine_threadsafe(coro, loop)


def stop_loop() -> None:
    global _loop
    if _loop is not None and _loop.is_running():
        _loop.call_soon_threadsafe(_loop.stop)
