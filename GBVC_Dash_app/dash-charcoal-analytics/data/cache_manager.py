"""
Cache Manager utilities.
"""

from __future__ import annotations

import logging
from typing import Optional

from flask_caching import Cache

from config.settings import Settings

logger = logging.getLogger(__name__)

_CACHE: Optional[Cache] = None


class CacheManager:
    """Manage application-level caching."""

    def __init__(self, app=None) -> None:
        self.cache: Optional[Cache] = None
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        """Bind cache to Flask/Dash app."""
        config = {
            "CACHE_TYPE": Settings.CACHE_TYPE,
            "CACHE_DEFAULT_TIMEOUT": Settings.CACHE_DEFAULT_TIMEOUT,
        }
        if Settings.CACHE_TYPE == "RedisCache":
            config["CACHE_REDIS_URL"] = Settings.REDIS_URL
            logger.info("Initializing Redis cache (%s)", Settings.REDIS_URL)
        else:
            logger.info("Initializing SimpleCache (in-memory)")

        self.cache = Cache(app.server, config=config)  # type: ignore[arg-type]
        return self.cache

    def clear(self) -> None:
        """Clear the cache."""
        if self.cache:
            self.cache.clear()
            logger.info("Cache cleared")


def init_cache(app):
    """Initialize global cache and return it."""
    global _CACHE  # noqa: PLW0603
    manager = CacheManager(app)
    _CACHE = manager.cache
    return _CACHE


def get_cache() -> Optional[Cache]:
    """Return global cache instance."""
    return _CACHE

