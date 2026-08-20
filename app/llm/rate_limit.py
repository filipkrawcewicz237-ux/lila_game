from __future__ import annotations

import time

_last_ok_at: dict[int, float] = {}


def allow_llm_call(user_id: int, min_interval_seconds: float) -> bool:
    now = time.monotonic()
    last = _last_ok_at.get(user_id)
    if last is not None and now - last < min_interval_seconds:
        return False
    return True


def mark_llm_call(user_id: int) -> None:
    _last_ok_at[user_id] = time.monotonic()
