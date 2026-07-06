"""Utilities for converting arbitrary conversation history into valid chat-message formats.

Backend-only fix.

Supports:
- Gradio chat history (list[(user, assistant)])
- Frontend-like history formats
- Tuples
- Strings
- Legacy message formats

Validation ensures:
- role exists
- content exists
- content is not null
- content is string

These utilities intentionally do not modify any UI code.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple, Union
import logging

logger = logging.getLogger("newsmind.chat_message_utils")

Role = str


def _coerce_content(value: Any) -> str:
    if value is None:
        return ""
    # Ensure not returning non-string values.
    if isinstance(value, str):
        return value
    try:
        return str(value)
    except Exception:
        return ""


def validate_message_dict(msg: Dict[str, Any]) -> Dict[str, str]:
    role = msg.get("role")
    content = msg.get("content")

    if role is None or not isinstance(role, str) or not role.strip():
        raise ValueError("Invalid chat message: missing/invalid 'role'")

    if content is None:
        raise ValueError("Invalid chat message: missing 'content'")

    content_s = _coerce_content(content)
    # content must not be empty only if it is present; requirement says must not be null.
    if content_s is None:
        raise ValueError("Invalid chat message: 'content' could not be coerced")

    return {"role": role, "content": content_s}


def normalize_to_message_dicts(
    history: Any,
    *,
    system_prompt: Optional[str] = None,
    default_role: str = "user",
) -> List[Dict[str, str]]:
    """Convert various legacy/unknown history formats into:

    [ {"role": "system"|"user"|"assistant"|..., "content": "..."}, ... ]
    """

    messages: List[Dict[str, str]] = []

    if system_prompt and isinstance(system_prompt, str) and system_prompt.strip():
        messages.append({"role": "system", "content": system_prompt.strip()})

    if history is None:
        return messages

    # String => treat as user message.
    if isinstance(history, str):
        messages.append({"role": default_role, "content": history})
        return messages

    # Tuple => (user, assistant) or (role, content)
    if isinstance(history, tuple):
        if len(history) == 2:
            a, b = history
            # (role, content)
            if isinstance(a, str) and isinstance(b, str) and a in {"system", "user", "assistant"}:
                messages.append({"role": a, "content": b})
            else:
                # (user, assistant)
                messages.append({"role": "user", "content": _coerce_content(a)})
                if b is not None and _coerce_content(b) != "":
                    messages.append({"role": "assistant", "content": _coerce_content(b)})
            return messages

    # Gradio-style history: list[(user, assistant)]
    if isinstance(history, Sequence) and not isinstance(history, (bytes, bytearray, dict)):
        for item in history:
            if item is None:
                continue

            # item can be tuple(user, assistant)
            if isinstance(item, tuple) and len(item) == 2:
                u, a = item
                messages.append({"role": "user", "content": _coerce_content(u)})
                if a is not None:
                    messages.append({"role": "assistant", "content": _coerce_content(a)})
                continue

            # item can be dict message
            if isinstance(item, dict):
                # If legacy dict has different keys, attempt mapping.
                role = item.get("role")
                content = item.get("content")
                if role is None and "type" in item:
                    role = item.get("type")
                if content is None and "text" in item:
                    content = item.get("text")

                if role is None:
                    role = default_role

                messages.append({"role": str(role), "content": _coerce_content(content)})
                continue

            # item can be string => user
            if isinstance(item, str):
                messages.append({"role": default_role, "content": item})
                continue

            # Unknown => stringified user
            messages.append({"role": default_role, "content": _coerce_content(item)})

        return messages

    # dict with role/content
    if isinstance(history, dict):
        if "role" in history or "content" in history:
            role = history.get("role")
            content = history.get("content")
            messages.append({"role": str(role) if role is not None else default_role, "content": _coerce_content(content)})
            return messages

    # Fallback
    messages.append({"role": default_role, "content": _coerce_content(history)})
    return messages


def normalize_messages_for_openai(
    history: Any,
    *,
    system_prompt: Optional[str] = None,
) -> List[Dict[str, str]]:
    """Return validated message dicts compatible with OpenAI chat API.

    If conversion fails, returns best-effort sanitized message list.
    """
    try:
        msgs = normalize_to_message_dicts(history, system_prompt=system_prompt)
        validated = [validate_message_dict(m) for m in msgs]
        return validated
    except Exception as exc:
        logger.warning("[normalize_messages_for_openai] failed: %s", exc)
        # Recover: always return a minimal message list.
        content = "Sorry—something went wrong while preparing your chat message."
        if isinstance(history, str) and history.strip():
            content = history
        elif isinstance(history, tuple) and len(history) >= 1:
            content = _coerce_content(history[0])

        base = []
        if system_prompt and system_prompt.strip():
            base.append({"role": "system", "content": system_prompt.strip()})
        base.append({"role": "user", "content": _coerce_content(content)})
        return base


def try_import_langchain_messages():
    """Lazy import to avoid hard dependency at import time."""
    try:
        from langchain_core.messages import (
            HumanMessage,
            AIMessage,
            SystemMessage,
            BaseMessage,
        )
        return HumanMessage, AIMessage, SystemMessage, BaseMessage
    except Exception:
        return None


def normalize_messages_for_langchain(history: Any, *, system_prompt: Optional[str] = None):
    """Convert history into LangChain message objects (HumanMessage/AIMessage/SystemMessage).

    If LangChain isn't available, falls back to dict format.
    """
    lc = try_import_langchain_messages()
    if not lc:
        return normalize_messages_for_openai(history, system_prompt=system_prompt)

    HumanMessage, AIMessage, SystemMessage, BaseMessage = lc

    msgs = normalize_to_message_dicts(history, system_prompt=system_prompt)

    result: List[BaseMessage] = []
    for m in msgs:
        try:
            vm = validate_message_dict(m)
            role = vm["role"]
            content = vm["content"]
            if role == "system":
                result.append(SystemMessage(content=content))
            elif role == "assistant":
                result.append(AIMessage(content=content))
            else:
                # Treat 'user' and anything else as human.
                result.append(HumanMessage(content=content))
        except Exception as exc:
            logger.warning("[normalize_messages_for_langchain] skip invalid message: %s", exc)

    # Ensure at least one message
    if not result:
        content = "Sorry—chat message could not be prepared."
        result.append(HumanMessage(content=content))

    return result

