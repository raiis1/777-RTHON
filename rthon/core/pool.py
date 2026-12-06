"""Bounded ThreadPoolExecutor for 777 RTHON (@Source_R777 | Dev: @QQCQQC)."""
from __future__ import annotations
import asyncio, os
from concurrent.futures import Future, ThreadPoolExecutor
from functools import partial, wraps
from typing import Any, Callable
from .logger import logging

_LOG = logging.getLogger(__name__)
_MAX_WORKERS = int(os.environ.get("RTHON_MAX_WORKERS", "4"))
_EXECUTOR = ThreadPoolExecutor(max_workers=_MAX_WORKERS, thread_name_prefix="rthon777")

def submit_thread(func: Callable[..., Any], *args: Any, **kwargs: Any) -> Future:
    return _EXECUTOR.submit(func, *args, **kwargs)

def run_in_thread(func: Callable[..., Any]) -> Callable[..., Any]:
    @wraps(func)
    async def wrapper(*args: Any, **kwargs: Any) -> Any:
        return await asyncio.get_running_loop().run_in_executor(_EXECUTOR, partial(func, *args, **kwargs))
    return wrapper

def _get() -> ThreadPoolExecutor:
    return _EXECUTOR

def _stop() -> None:
    _EXECUTOR.shutdown(wait=False)
