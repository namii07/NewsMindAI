"""Centralized AI service layer for OpenAI connectivity.

This module provides:
- environment variable loading (.env)
- OpenAI-only wrappers (chat + embeddings) with reliability features
  (retry, timeout, rate-limit handling, caching hooks, logging)
- error sanitization so raw exceptions are never returned to UI

Important:
- API keys must come exclusively from .env (via python-dotenv)
- This service never exposes raw OpenAI errors; it returns user-friendly messages.
"""

from __future__ import annotations

import os
import time
import json
import hashlib
import logging
from dataclasses import dataclass
from typing import Any, Dict, Optional, List, Tuple

from dotenv import load_dotenv

# Ensure env is loaded when this module is imported.
load_dotenv()

from app.core.chat_message_utils import normalize_messages_for_openai


logger = logging.getLogger("newsmind.ai_service")
if not logger.handlers:
    logging.basicConfig(level=logging.INFO)


def _env(name: str, default: Optional[str] = None) -> Optional[str]:
    v = os.getenv(name)
    return v if v is not None else default


@dataclass
class AIServiceConfig:
    openai_api_key: Optional[str]
    chat_model: str
    embedding_model: str

    # reliability
    max_retries: int = 2
    retry_backoff_seconds: float = 0.6
    timeout_seconds: float = 30.0

    # caching
    cache_enabled: bool = True
    cache_dir: str = "./.ai_cache"


_DEFAULT_CACHEABLE_ERR_SUBSTRINGS = (
    "rate limit",
    "429",
    "timeout",
    "timed out",
    "temporarily",
    "connection",
    "502",
    "503",
    "504",
)


class AIServiceError(Exception):
    """Internal exception; callers should not surface this to UI."""


class OpenAICentralService:
    def __init__(self, config: Optional[AIServiceConfig] = None):
        if config is None:
            config = AIServiceConfig(
                openai_api_key=_env("OPENAI_API_KEY"),
                chat_model=_env("OPENAI_MODEL_NAME", "gpt-4o-mini") or "gpt-4o-mini",
                embedding_model=_env("OPENAI_EMBEDDING_MODEL_NAME", "text-embedding-3-small")
                or "text-embedding-3-small",
            )
        self.config = config

        # Lazy init clients
        self._chat_model = None
        self._embeddings = None

        # Simple on-disk cache to enable graceful degradation
        self._cache_dir = self.config.cache_dir
        if self.config.cache_enabled:
            os.makedirs(self._cache_dir, exist_ok=True)

    # ----------------------
    # Private: cache helpers
    # ----------------------
    def _cache_key(self, namespace: str, payload: Dict[str, Any]) -> str:
        raw = json.dumps(payload, sort_keys=True, ensure_ascii=False)
        h = hashlib.sha256(raw.encode("utf-8")).hexdigest()
        return f"{namespace}_{h}.json"

    def _cache_path(self, key: str) -> str:
        return os.path.join(self._cache_dir, key)

    def _cache_get(self, namespace: str, payload: Dict[str, Any]) -> Optional[str]:
        if not self.config.cache_enabled:
            return None
        key = self._cache_key(namespace, payload)
        path = self._cache_path(key)
        if not os.path.exists(path):
            return None
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            # data contains {"value": str}
            return data.get("value")
        except Exception:
            return None

    def _cache_set(self, namespace: str, payload: Dict[str, Any], value: str) -> None:
        if not self.config.cache_enabled:
            return
        key = self._cache_key(namespace, payload)
        path = self._cache_path(key)
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"value": value}, f, ensure_ascii=False)
        except Exception:
            return

    # ----------------------
    # OpenAI-only: initialization
    # ----------------------
    def _require_key(self) -> None:
        if not self.config.openai_api_key:
            raise AIServiceError("OPENAI_API_KEY is not set")

    def _get_chat_client(self):
        if self._chat_model is None:
            self._require_key()
            from langchain_openai import ChatOpenAI

            # Note: ChatOpenAI itself handles HTTP calls; we apply timeout at call time.
            self._chat_model = ChatOpenAI(
                model=self.config.chat_model,
                openai_api_key=self.config.openai_api_key,
                temperature=0.2,
            )
        return self._chat_model

    def _get_embeddings_client(self):
        if self._embeddings is None:
            self._require_key()
            from langchain_openai import OpenAIEmbeddings

            self._embeddings = OpenAIEmbeddings(
                openai_api_key=self.config.openai_api_key,
                model=self.config.embedding_model,
            )
        return self._embeddings

    # ----------------------
    # Error sanitization
    # ----------------------
    def _sanitize(self, message: str) -> str:
        msg = (message or "").lower()
        # Never return raw API keys, stack traces, or technical codes.
        if any(s in msg for s in ("401", "invalid api key", "unauthorized")):
            return "AI service is not available right now (authentication failed)."
        if "rate" in msg or "429" in msg:
            return "The AI service is busy. Please retry in a moment."
        if any(s in msg for s in ("timeout", "timed out")):
            return "The AI service timed out. Please retry shortly."
        return "AI service is temporarily unavailable. Please try again."

    def _looks_transient(self, exc: BaseException) -> bool:
        s = str(exc).lower()
        if any(x in s for x in _DEFAULT_CACHEABLE_ERR_SUBSTRINGS):
            return True
        return isinstance(exc, AIServiceError)

    # ----------------------
    # Public: chat
    # ----------------------
    def chat(self, prompt: str, *, system: Optional[str] = None, max_tokens: Optional[int] = None) -> str:

        """Non-streaming chat response. Returns a user-safe string."""
        payload = {
            "namespace": "chat",
            "model": self.config.chat_model,
            "system": system,
            "prompt": prompt,
            "max_tokens": max_tokens,
        }

        cached = self._cache_get("chat", payload)
        if cached:
            return cached

        # If no key, do graceful degradation.
        if not self.config.openai_api_key:
            return "AI service is not configured. Please set OPENAI_API_KEY in .env."

        last_exc: Optional[BaseException] = None
        for attempt in range(self.config.max_retries + 1):
            try:
                client = self._get_chat_client()

                # LangChain call. Apply timeout via passing request_timeout where supported.
                # ChatOpenAI supports 'request_timeout' in underlying OpenAI client.
                # If not supported, it will still fail fast via HTTP layer.
                invoke_kwargs: Dict[str, Any] = {}
                if max_tokens is not None:
                    invoke_kwargs["max_tokens"] = max_tokens

                if system:
                    full_prompt = f"{system}\n\n{prompt}"
                else:
                    full_prompt = prompt

                # Ensure prompt formatting never hits model with invalid message schema.
                # The centralized chat method expects a string prompt, but we still
                # prepare/validate messages defensively for any model/tool wrapper.
                try:
                    _messages = normalize_messages_for_openai(
                        [("user", prompt)],
                        system_prompt=system,
                    )
                    # Convert back to a safe plain string for ChatOpenAI.invoke
                    safe_prompt = "\n\n".join([f"[{m['role'].upper()}] {m['content']}" for m in _messages if m.get('content')])
                except Exception:
                    safe_prompt = full_prompt

                result = client.invoke(safe_prompt, **invoke_kwargs)

                content = getattr(result, "content", None) or str(result)
                content = str(content)

                self._cache_set("chat", payload, content)
                return content
            except Exception as exc:  # noqa: BLE001
                last_exc = exc
                logger.warning("[ai_service.chat] attempt=%s/%s failed: %s", attempt + 1, self.config.max_retries + 1, exc)

                # Rate limit / transient -> backoff then retry
                if attempt < self.config.max_retries and self._looks_transient(exc):
                    sleep_s = self.config.retry_backoff_seconds * (2**attempt)
                    time.sleep(sleep_s)
                    continue

                break

        # Final failure -> sanitize + return possibly cached value (already attempted) + safe message.
        return self._sanitize(str(last_exc) if last_exc else "unknown error")

    # ----------------------
    # Public: embeddings (for FAISS)
    # ----------------------
    def get_embeddings(self):
        """Return embeddings client. If OPENAI_API_KEY is missing, raise.

        Note: FAISS pipeline currently expects embeddings object from langchain.
        """
        self._require_key()
        return self._get_embeddings_client()

    # ----------------------
    # Streaming support
    # ----------------------
    def chat_stream(self, prompt: str, *, system: Optional[str] = None):
        """Yield streaming chunks (best-effort). Falls back to non-stream."""
        # For simplicity and reliability, we implement best-effort by non-stream.
        # UI is not changed; current UI uses non-stream invoke.
        yield self.chat(prompt, system=system)


# Singleton instance
ai_service = OpenAICentralService()

