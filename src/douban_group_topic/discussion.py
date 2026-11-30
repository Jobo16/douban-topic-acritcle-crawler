"""Live crawl: discussion list (table) and topic pages — adapted from KKCHANNEL-kk/douban_group_spider."""

from __future__ import annotations

import csv
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode

import httpx
from bs4 import BeautifulSoup

LIST_HEADERS = [
    "title",
    "elite",
    "url",
    "author-name",
    "author-url",
    "r-count",
    "time",
    "page",
    "rank",
    "timestamp",
]
CONTENT_HEADERS = [
    "url",
    "user",
    "user_url",
    "content",
    "time",
    "react_num",
    "collect_num",
    "timestamp",
]
REPLY_HEADERS = [
    "url",
    "comment_id",
    "user",
    "user_url",
    "comment",
    "time",
    "reply_to",
    "timestamp",
]


def _discussion_base_url(group_id: str) -> str:
    return f"https://www.douban.com/group/{group_id}/discussion?"


def fetch_discussion_page(
    client: httpx.Client, base_url: str, page_index: int
) -> str | None:
    params = {"start": page_index * 25, "type": "new"}
    try:
        resp = client.get(base_url, params=params)
        if resp.status_code == 200:
            return resp.text
    except httpx.HTTPError as exc:
        print(f"HTTP error {base_url}?{urlencode(params)}: {exc}")
    return None


def parse_discussion_table(html: str, page: int) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    table = soup.find("table", class_="olt")
    if not table:
        return []
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    rows = []
    for rk, tr in enumerate(table.find_all("tr")[1:], start=1):
        tds = tr.find_all("td")
        if len(tds) < 4:
            continue
        title_a = tds[0].find("a")
        if not title_a:
            continue
        author_a = tds[1].find("a")
        rows.append(
            {
                "title": title_a.get("title") or title_a.get_text(strip=True),
                "elite": 1 if tds[0].find(class_="elite_topic_lable") else 0,
                "url": title_a.get("href", ""),
                "author-name": author_a.get_text(strip=True) if author_a else "",
                "author-url": author_a.get("href", "") if author_a else "",
                "r-count": tds[2].get_text(strip=True),
                "time": tds[3].get_text(strip=True),
                "page": page,
                "rank": rk,
                "timestamp": timestamp,
            }
        )
    return rows


def crawl_discussion_list(
    client: httpx.Client,
    group_id: str,
    *,
    max_pages: int = 5,
    delay: float = 2.0,
) -> list[dict]:
    base_url = _discussion_base_url(group_id)
    all_rows: list[dict] = []
    seen: set[tuple[str, str]] = set()

    for i in range(max_pages):
        print(f"list page {i + 1}/{max_pages}")
        html = fetch_discussion_page(client, base_url, i)
        if not html:
            break
        page_rows = parse_discussion_table(html, i + 1)
        if not page_rows:
            break
        for row in page_rows:
            key = (row["title"], row["url"])
            if key in seen:
                continue
            seen.add(key)
            all_rows.append(row)
        if delay > 0:
            time.sleep(delay)
    return all_rows


def write_csv(path: Path, headers: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=headers, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def _parse_comment_li(li, url: str, timestamp: str) -> dict | None:
    try:
        cid = li.get("id", "").replace("comment-", "")
        user_a = li.select(".reply-doc > .bg-tip-default > a")[0]
        comment_div = li.find("div", class_="reply-content")
        if not comment_div:
            return None
        reply_to = ""
        if (q := comment_div.find("div", class_="reply-quote")):
            qid = q.get("id", "")
            reply_to = qid.replace("reply_", "").replace("comment_", "")
            comment_div = comment_div.find("p", class_="reply-content") or comment_div
        return {
            "url": url,
            "comment_id": cid,
            "user": user_a.get_text(strip=True),
            "user_url": user_a.get("href", ""),
            "comment": comment_div.get_text(strip=True),
            "time": li.select(".reply-doc > .pubtime")[0].get_text(strip=True),
            "reply_to": reply_to,
            "timestamp": timestamp,
        }
    except (IndexError, AttributeError):
        return None


def crawl_topic(client: httpx.Client, url: str, *, comment_delay: float = 1.5) -> tuple[dict | None, list[dict]]:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        resp = client.get(url)
        resp.raise_for_status()
    except httpx.HTTPError as exc:
        print(f"skip topic {url}: {exc}")
        return None, []

    soup = BeautifulSoup(resp.text, "lxml")
    content_raw = soup.find("div", class_="topic-doc")
    if not content_raw:
        return None, []

    user_a = content_raw.select("h3 > .from > a")[0]
    time_el = content_raw.select("h3 > .create-time")[0]
    link_report = content_raw.find("div", id="link-report")
    react_el = soup.find("div", class_="action-react")
    collect_el = soup.find("div", class_="action-collect")

    content_row = {
        "url": url,
        "user": user_a.get_text(strip=True),
        "user_url": user_a.get("href", ""),
        "content": link_report.get_text(strip=True) if link_report else "",
        "time": time_el.get_text(strip=True),
        "react_num": react_el.find("span", class_="react-num").get_text(strip=True) if react_el else "",
        "collect_num": collect_el.find("span", class_="react-num").get_text(strip=True) if collect_el else "",
        "timestamp": timestamp,
    }

    comments: list[dict] = []
    comment_ul = soup.find("ul", id="comments")
    comment_list = comment_ul.find_all("li") if comment_ul else []
    page = 1
    while soup.select(".paginator > .next > a"):
        page += 1
        try:
            resp = client.get(url, params={"start": page * 100})
            resp.raise_for_status()
        except httpx.HTTPError:
            break
        soup = BeautifulSoup(resp.text, "lxml")
        comment_ul = soup.find("ul", id="comments")
        if comment_ul:
            comment_list.extend(comment_ul.find_all("li"))
        if comment_delay > 0:
            time.sleep(comment_delay)

    for li in comment_list:
        if row := _parse_comment_li(li, url, timestamp):
            comments.append(row)

    return content_row, comments


def crawl_topics_from_list(
    client: httpx.Client,
    list_csv: Path,
    out_dir: Path,
    *,
    limit: int | None = None,
    topic_delay: float = 1.0,
) -> None:
    import csv as csvmod

    urls: list[str] = []
    with list_csv.open(encoding="utf-8-sig") as f:
        for row in csvmod.DictReader(f):
            if u := row.get("url"):
                urls.append(u)
    if limit:
        urls = urls[:limit]

    contents: list[dict] = []
    replies: list[dict] = []
    for i, url in enumerate(urls, 1):
        print(f"topic {i}/{len(urls)}: {url}")
        content, comments = crawl_topic(client, url)
        if content:
            contents.append(content)
        replies.extend(comments)
        if topic_delay > 0:
            time.sleep(topic_delay)

    write_csv(out_dir / "discussion_content.csv", CONTENT_HEADERS, contents)
    write_csv(out_dir / "discussion_reply.csv", REPLY_HEADERS, replies)