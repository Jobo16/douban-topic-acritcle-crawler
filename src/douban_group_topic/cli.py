"""CLI: douban-group parse | crawl list | crawl topics."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer

from douban_group_topic.discussion import (
    LIST_HEADERS,
    crawl_discussion_list,
    crawl_topics_from_list,
    write_csv,
)
from douban_group_topic.http_client import build_client
from douban_group_topic.detect import detect_layout_file
from douban_group_topic.offline import extract_posts_from_html

app = typer.Typer(
    no_args_is_help=True,
    help="Douban group topics: offline gallery HTML or live discussion crawl (local use).",
)

parse_app = typer.Typer(help="Parse saved HTML (no network).")
crawl_app = typer.Typer(help="Live crawl (requires DOUBAN_COOKIE or --cookie).")
app.add_typer(parse_app, name="parse")
app.add_typer(crawl_app, name="crawl")


@parse_app.command("gallery")
def parse_gallery(
    input: Path = typer.Option(Path("text.html"), "--input", "-i"),
    output: Path = typer.Option(Path("posts_data.csv"), "--output", "-o"),
) -> None:
    """Gallery feed snapshot (div.gallery-topic-item) → posts_data.csv."""
    layout = detect_layout_file(input)
    if layout == "unknown":
        typer.echo("Warning: unrecognized HTML layout; trying gallery parser anyway.")
    elif layout == "discussion-table":
        typer.echo(
            "Detected discussion table HTML. Prefer: save a gallery feed page, or "
            "`douban-group crawl list <group_id>` for live data."
        )
    count = extract_posts_from_html(input, output)
    typer.echo(f"Wrote {count} rows → {output}")


@parse_app.command("auto")
def parse_auto(
    input: Path = typer.Option(Path("text.html"), "--input", "-i"),
    output: Path = typer.Option(Path("posts_data.csv"), "--output", "-o"),
) -> None:
    """Detect layout and run gallery parser (discussion table → hint only)."""
    parse_gallery(input=input, output=output)


@crawl_app.command("list")
def crawl_list(
    group_id: str = typer.Argument(..., help="Douban group numeric id, e.g. 711982"),
    output: Path = typer.Option(Path("output/discussion_list.csv"), "--output", "-o"),
    max_pages: int = typer.Option(5, "--max-pages", "-n"),
    delay: float = typer.Option(2.0, "--delay"),
    cookie: Optional[str] = typer.Option(None, "--cookie", envvar="DOUBAN_COOKIE"),
) -> None:
    """Discussion table pagination (25/page) → discussion_list.csv."""
    client = build_client(cookie)
    rows = crawl_discussion_list(client, group_id, max_pages=max_pages, delay=delay)
    write_csv(output, LIST_HEADERS, rows)
    typer.echo(f"Wrote {len(rows)} rows → {output}")


@crawl_app.command("topics")
def crawl_topics(
    list_csv: Path = typer.Option(Path("output/discussion_list.csv"), "--input", "-i"),
    out_dir: Path = typer.Option(Path("output"), "--out-dir", "-d"),
    limit: Optional[int] = typer.Option(None, "--limit"),
    delay: float = typer.Option(1.0, "--delay"),
    cookie: Optional[str] = typer.Option(None, "--cookie", envvar="DOUBAN_COOKIE"),
) -> None:
    """Fetch each topic URL + comment pages → discussion_content/reply.csv."""
    client = build_client(cookie)
    crawl_topics_from_list(client, list_csv, out_dir, limit=limit, topic_delay=delay)
    typer.echo(f"Wrote topic CSVs under {out_dir}")


if __name__ == "__main__":
    app()