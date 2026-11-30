#!/usr/bin/env python3
"""Backward-compatible entry: gallery HTML → posts_data.csv."""

from pathlib import Path

from douban_group_topic.offline import extract_posts_from_html

if __name__ == "__main__":
    count = extract_posts_from_html(Path("text.html"), Path("posts_data.csv"))
    print(f"数据提取完成，共 {count} 条 → posts_data.csv")