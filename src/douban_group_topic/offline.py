"""Parse saved Douban group gallery list HTML (gallery-topic-item)."""

from __future__ import annotations

import csv
import re
from pathlib import Path

from bs4 import BeautifulSoup

GALLERY_HEADERS = ["作者", "创作时间", "回应数", "点赞数", "帖子URL", "帖子内容"]


def parse_gallery_html(html: str) -> list[list[str]]:
    soup = BeautifulSoup(html, "lxml")
    posts = soup.find_all("div", class_="gallery-topic-item")
    rows: list[list[str]] = []

    for post in posts:
        try:
            author_elem = post.find("a", class_="author")
            author = author_elem.text.strip() if author_elem else ""

            time_elem = post.find("time", class_="time")
            create_time = ""
            post_url = ""
            if time_elem and (link := time_elem.find("a")):
                create_time = link.text.strip()
                post_url = link.get("href", "")

            comments_count = "0"
            if comments_elem := post.find("a", class_="comments-count"):
                if m := re.search(r"(\d+)", comments_elem.get_text()):
                    comments_count = m.group(1)

            likes_count = "0"
            likes_elem = post.find("a", class_="btn status-up") or post.find(
                "a", class_="btn groupTopic-up"
            )
            if likes_elem and (span := likes_elem.find("span")):
                likes_count = span.text.strip()

            content = ""
            if content_elem := post.find("pre", class_="status-full"):
                content = content_elem.get_text().strip()
            elif content_elem := post.find("pre", class_="status-preview") or post.find(
                "pre", class_="groupTopic-preview-content"
            ):
                content = content_elem.get_text().strip()
                content = re.sub(r"\.\.\.(.*?)\(展开\)", "", content)
                content = re.sub(r"\.\.\.(.*?)\(查看\)", "", content)

            content = re.sub(r"\s+", " ", content).strip()
            if not content:
                content = "此帖只有图片"
            elif post_url and "..." in content:
                content += f" [查看完整内容: {post_url}]"

            if author and create_time:
                rows.append(
                    [author, create_time, comments_count, likes_count, post_url, content]
                )
        except Exception:
            continue
    return rows


def extract_posts_from_html(html_path: Path, csv_path: Path) -> int:
    html = html_path.read_text(encoding="utf-8")
    rows = parse_gallery_html(html)
    with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(GALLERY_HEADERS)
        writer.writerows(rows)
    return len(rows)