"""HTTP helpers for Douban discussion crawl."""

from __future__ import annotations

import os
import time
from typing import Callable

import httpx

DEFAULT_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def build_client(cookie: str | None = None) -> httpx.Client:
    cookie = cookie or os.environ.get("DOUBAN_COOKIE", "")
    headers = {"User-Agent": DEFAULT_UA}
    if cookie:
        headers["Cookie"] = cookie
    return httpx.Client(headers=headers, follow_redirects=True, timeout=30.0)


def throttle(delay: float, fn: Callable[[], str | None]) -> str | None:
    if delay > 0:
        time.sleep(delay)
    return fn()