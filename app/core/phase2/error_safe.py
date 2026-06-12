"""Centralized safe rendering and user-friendly messages for Phase 2.

This module is used by the UI wrappers to ensure:
- no raw exceptions reach users
- no forbidden error strings are shown
- modules degrade gracefully with cached/sample fallback
"""

from __future__ import annotations

import time
import traceback
from typing import Any, Callable, Optional


FORBIDDEN_SUBSTRINGS = [
    "Error",
    "401",
    "Invalid API Key",
    "Agent Processing Error",
    "Agent processing error",
    "traceback",
    "Traceback",
]


def log_internal(msg: str, exc: Optional[BaseException] = None) -> None:
    # Keep logs internal; Gradio will not display these.
    if exc is None:
        print(msg)
        return
    print(msg)
    try:
        traceback.print_exc()
    except Exception:
        pass


def _sanitize_user_text(text: str) -> str:
    # Avoid forbidden user-facing strings.
    t = text or ""
    for bad in FORBIDDEN_SUBSTRINGS:
        if bad in t:
            # Replace the entire string with a generic message.
            t = "Module temporarily unavailable."
            break
    return t


def safe_call(
    fn: Callable[..., Any],
    *,
    user_fallback: str,
    retries: int = 1,
    retry_delay_seconds: float = 0.25,
    log_context: str = "",
    **kwargs: Any,
) -> Any:
    """Call fn with retries; return user_fallback on failure.

    This function never raises.
    """
    last_exc: Optional[BaseException] = None
    for attempt in range(retries + 1):
        try:
            return fn(**kwargs)
        except Exception as exc:  # noqa: BLE001
            last_exc = exc
            log_internal(f"[safe_call] failure {attempt+1}/{retries+1} {log_context}", exc)
            if attempt < retries:
                time.sleep(retry_delay_seconds)
                continue

    return _sanitize_user_text(user_fallback)


def user_message_prediction_unavailable() -> str:
    return "Forecast module currently unavailable. Retrying analysis..."


def user_message_additional_data_required() -> str:
    return "Additional data required to continue. Please run research first."


def user_message_retrying_analysis() -> str:
    return "Retrying analysis with fallback intelligence modules..."

