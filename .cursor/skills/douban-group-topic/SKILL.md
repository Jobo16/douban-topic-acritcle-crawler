---
name: douban-group-topic
description: >-
  Extracts Douban group (豆瓣小组) topic data locally: offline gallery HTML to CSV,
  or live discussion list and topic pages via httpx with optional DOUBAN_COOKIE.
  Use when the user mentions 豆瓣小组, douban group, discussion crawl, gallery-topic-item,
  posts_data.csv, or exporting group posts without a hosted scraper service.
---

# Douban group topic (local)

## When to use

- **Offline** (no login): user saved a group feed page as HTML (`gallery-topic-item`).
- **Online** (cookie required): paginate `group/{id}/discussion`, then fetch topics + replies.

## Setup

```bash
cd <repo-root>
python -m venv .venv && source .venv/bin/activate
pip install -e .
```

## Commands

```bash
# Offline (v1 behavior)
douban-group parse gallery -i text.html -o posts_data.csv
# or: python main.py

# Live list (set cookie from logged-in browser)
export DOUBAN_COOKIE='dbcl2="..."'
douban-group crawl list 711982 -o output/discussion_list.csv --max-pages 3 --delay 2

douban-group crawl topics -i output/discussion_list.csv -d output --limit 20 --delay 1
```

## Outputs

| File | Mode |
|------|------|
| `posts_data.csv` | Offline gallery (中文 headers) |
| `discussion_list.csv` | Live list |
| `discussion_content.csv` / `discussion_reply.csv` | Live topics |

## Agent checklist

1. Confirm **offline vs live**; never commit `text.html` or CSV with user data.
2. Live crawl: verify `DOUBAN_COOKIE` or `--cookie`; use `--max-pages` / `--limit` for trials.
3. Prefer delays ≥1s; stop if redirected to login.

## Compliance

Personal research / own-group archive only. Respect [Douban terms](https://www.douban.com/about). Do not redistribute scraped text at scale.

## Reference

- `AGENT_NOTES.md` (if present in monorepo) — selector and schema details
- `ATTRIBUTION.md` — upstream projects