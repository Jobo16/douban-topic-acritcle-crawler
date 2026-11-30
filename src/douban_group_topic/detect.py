"""Detect which Douban HTML layout is in a saved file."""

from __future__ import annotations

from pathlib import Path

from bs4 import BeautifulSoup


def detect_layout(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    if soup.find("div", class_="gallery-topic-item"):
        return "gallery"
    if soup.find("table", class_="olt"):
        return "discussion-table"
    return "unknown"


def detect_layout_file(path: Path) -> str:
    return detect_layout(path.read_text(encoding="utf-8"))