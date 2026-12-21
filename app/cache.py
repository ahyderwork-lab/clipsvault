"""Thread-safe in-memory TTL cache for extracted media metadata to reduce platform rate-limits."""

from __future__ import annotations

import copy
import threading
import time
from collections import OrderedDict
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

# Tracking query parameters that don't identify the video
STRIP_QUERY_KEYS = {
    "igsh", "igshid", "utm_source", "utm_medium", "utm_campaign", "utm_term",
    "utm_content", "si", "s", "t", "feature", "fbclid", "is_from_webapp",
    "sender_device", "_r", "_t", "ref", "ref_src", "ref_url",
}


def canonical_cache_key(url: str) -> str:
    """Normalize a social media URL for cache deduplication."""
    try:
        parsed = urlparse(url.strip())
        host = (parsed.hostname or "").lower()
        path = parsed.path.rstrip("/")
        filtered_q = [
            (k, v)
            for k, v in parse_qsl(parsed.query, keep_blank_values=False)
            if k.lower() not in STRIP_QUERY_KEYS
        ]
        filtered_q.sort()
        return urlunparse((parsed.scheme.lower(), host, path, "", urlencode(filtered_q), ""))
    except Exception:
        return url.strip()


class MetadataCache:
    """Bounded LRU + TTL cache for /api/analyze responses."""

    def __init__(self, max_items: int = 256, ttl_seconds: int = 600) -> None:
        self._max_items = max_items
        self._ttl = ttl_seconds
        self._store: OrderedDict[str, tuple[float, dict[str, Any]]] = OrderedDict()
        self._lock = threading.Lock()

    def get(self, url: str) -> dict[str, Any] | None:
        key = canonical_cache_key(url)
        now = time.time()
        with self._lock:
            entry = self._store.get(key)
            if not entry:
                return None
            expires_at, data = entry
            if now > expires_at:
                del self._store[key]
                return None
            self._store.move_to_end(key)
            return copy.deepcopy(data)

    def set(self, url: str, data: dict[str, Any]) -> None:
        key = canonical_cache_key(url)
        now = time.time()
        with self._lock:
            self._store[key] = (now + self._ttl, copy.deepcopy(data))
            self._store.move_to_end(key)
            while len(self._store) > self._max_items:
                self._store.popitem(last=False)


metadata_cache = MetadataCache(max_items=256, ttl_seconds=600)
