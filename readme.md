# Douban group topic extractor

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Agent Skill](https://img.shields.io/badge/Cursor-Skill-8A2BE2)](.cursor/skills/douban-group-topic/SKILL.md)

**豆瓣小组帖子抓取（本地）** — offline gallery HTML → CSV, plus optional live discussion crawl.

> Repository slug keeps the historical typo `acritcle` for URL continuity.

## Quick start

```bash
pip install -e .

# Offline: save group page as text.html, then:
douban-group parse gallery
# or python main.py

# Live (needs logged-in cookie):
export DOUBAN_COOKIE='...'
douban-group crawl list <group_id> -n 3 -o output/discussion_list.csv
douban-group crawl topics -i output/discussion_list.csv -d output --limit 10
```

## Agent / Cursor

Skill path: [`.cursor/skills/douban-group-topic/SKILL.md`](.cursor/skills/douban-group-topic/SKILL.md)

## Credits

See [ATTRIBUTION.md](ATTRIBUTION.md). Patterns from [KKCHANNEL-kk/douban_group_spider](https://github.com/KKCHANNEL-kk/douban_group_spider).

## Compliance

Personal or authorized research only. Respect [Douban terms](https://www.douban.com/about).