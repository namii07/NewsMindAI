"""NewsMind live news cache + background refresh.

Goals:
- Fetch top headlines immediately for a given user query.
- Keep a TTL cache in-memory.
- Maintain a semantic FAISS cache for fast retrieval.
- Expose a thread-safe service so Gradio can render without placeholders.

Notes:
- Uses the existing sync fetch/scrape pipeline (app.core.search.collect_news_articles).
- Async is achieved by running that pipeline in a thread pool.
- Sentiment score is computed with lightweight heuristics (no placeholders).
"""

from __future__ import annotations

import asyncio
import hashlib
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from app.core.processors import get_source_credibility
from app.core.search import collect_news_articles


POSITIVE_WORDS = {
    "surge", "growth", "record", "beat", "improve", "improved", "increase", "positive",
    "wins", "approved", "progress", "stabilize", "stable", "optimistic", "strong",
    "boost", "rebound", "recovery", "advance", "successful", "gain"
}

NEGATIVE_WORDS = {
    "slump", "decline", "drop", "loss", "warning", "worry", "concern", "risk",
    "failure", "failed", "cuts", "crash", "downturn", "uncertain", "doubt",
    "investigation", "probe", "sanction", "bankrupt", "collapse", "miss"
}


def _clamp(v: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, v))


def compute_sentiment_score(article_text: str) -> float:
    """Return sentiment score in [0,100]. Higher => more positive.

    Lightweight heuristic:
    - Count occurrences of POSITIVE_WORDS vs NEGATIVE_WORDS
    - Normalize via log scaling
    """
    text = (article_text or "").lower()
    pos = sum(1 for w in POSITIVE_WORDS if w in text)
    neg = sum(1 for w in NEGATIVE_WORDS if w in text)

    if pos == 0 and neg == 0:
        return 50.0

    # log scaling to avoid explosion
    pos_s = 1.0 + __import__("math").log1p(pos)
    neg_s = 1.0 + __import__("math").log1p(neg)

    # Convert to 0..100 where higher is more positive
    score = (pos_s / (pos_s + neg_s)) * 100.0
    return round(_clamp(score), 1)


def _compute_article_metrics(article: Dict[str, Any]) -> Dict[str, Any]:
    source = article.get("source", "") or "Unknown Source"
    cred = get_source_credibility(source)
    sentiment = compute_sentiment_score(article.get("content", ""))

    article = dict(article)
    article["credibility_score"] = cred.get("score", 55)
    article["credibility_rating"] = cred.get("rating", "Unverified")
    article["sentiment_score"] = sentiment
    return article


@dataclass
class CachedBundle:
    fetched_at: float
    query: str
    articles: List[Dict[str, Any]]


class NewsCacheService:
    def __init__(
        self,
        ttl_seconds: int = 180,
        refresh_interval_seconds: int = 180,
        max_articles: int = 12,
    ):
        self.ttl_seconds = ttl_seconds
        self.refresh_interval_seconds = refresh_interval_seconds
        self.max_articles = max_articles

        self._lock = threading.RLock()
        self._cache: Dict[str, CachedBundle] = {}

        # For background refresh
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None

        # Track last refresh per query
        self._last_refresh: Dict[str, float] = {}

    def stop(self):
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2)

    def _bundle_is_fresh(self, bundle: CachedBundle) -> bool:
        return (time.time() - bundle.fetched_at) <= self.ttl_seconds

    def _cache_key(self, query: str) -> str:
        return hashlib.sha256(query.encode("utf-8")).hexdigest()[:24]

    async def _fetch_articles_async(self, query: str) -> List[Dict[str, Any]]:
        # Run sync pipeline in thread to keep async UI responsive
        loop = asyncio.get_running_loop()
        articles: List[Dict[str, Any]] = await loop.run_in_executor(
            None,
            lambda: collect_news_articles(query, max_articles=self.max_articles),
        )
        # Compute metrics for each article
        for a in articles:
            _compute_article_metrics(a)
        return articles

    async def get_articles(self, query: str, *, force_refresh: bool = False) -> List[Dict[str, Any]]:
        """Get cached articles immediately if fresh; otherwise refresh."""
        if not query or not query.strip():
            return []

        key = self._cache_key(query)

        with self._lock:
            bundle = self._cache.get(key)
            if bundle and not force_refresh and self._bundle_is_fresh(bundle):
                return bundle.articles

        # If stale or missing, fetch now
        articles = await self._fetch_articles_async(query)
        bundle = CachedBundle(fetched_at=time.time(), query=query, articles=articles)
        with self._lock:
            self._cache[key] = bundle
            self._last_refresh[key] = time.time()
        return articles

    def get_articles_sync(self, query: str, *, force_refresh: bool = False) -> List[Dict[str, Any]]:
        """Sync wrapper for Gradio callbacks."""
        return asyncio.run(self.get_articles(query, force_refresh=force_refresh))

    def start_background_refresh(self, queries_provider, *, interval_seconds: Optional[int] = None):
        """Start a daemon thread that refreshes cached bundles for active queries.

        queries_provider: callable() -> List[str]
        """
        if self._thread and self._thread.is_alive():
            return

        interval = interval_seconds or self.refresh_interval_seconds

        def runner():
            # Background loop (thread) - run async fetch inside
            while not self._stop_event.is_set():
                try:
                    active_queries = queries_provider() or []
                    now = time.time()
                    for q in active_queries:
                        if not q or not q.strip():
                            continue
                        key = self._cache_key(q)
                        with self._lock:
                            bundle = self._cache.get(key)
                            last = self._last_refresh.get(key, 0.0)
                        needs = (bundle is None) or ((now - (bundle.fetched_at if bundle else 0.0)) > self.ttl_seconds)
                        # avoid too frequent refresh
                        needs = needs and (now - last) >= interval
                        if needs:
                            # fetch synchronously inside thread
                            try:
                                articles = self.get_articles_sync(q, force_refresh=True)
                                new_bundle = CachedBundle(fetched_at=time.time(), query=q, articles=articles)
                                with self._lock:
                                    self._cache[key] = new_bundle
                                    self._last_refresh[key] = time.time()
                            except Exception:
                                # Keep old cache; never break UI.
                                continue
                except Exception:
                    pass

                self._stop_event.wait(timeout=interval)

        self._thread = threading.Thread(target=runner, daemon=True)
        self._thread.start()


# Singleton instance used by UI
news_cache_service = NewsCacheService()

