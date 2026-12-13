"""Command-line interface for bili-archive headless browser plugin."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Sequence

from rich.console import Console
from rich.table import Table

from .archiver import ArchiveManager
from .browser import BrowserConfig
from .downloader import DownloadOptions, VideoDownloader
from .plugin import BiliHeadlessPlugin
from .space_scraper import ScrapeOptions

console = Console()


def _build_browser_config(args: argparse.Namespace) -> BrowserConfig:
    return BrowserConfig(
        headless=not getattr(args, "headed", False),
        cookies_file=getattr(args, "cookies", None),
        proxy=getattr(args, "proxy", None),
        timeout_ms=int(getattr(args, "timeout", 30) * 1000),
    )


def _git_commit_archive(archive_dir: Path, creator_name: str, added: int, total: int) -> None:
    """Stage archive metadata files (index/csv/README/catalog) and create a Git commit."""
    repo_root = Path.cwd()
    msg = f"archive: sync {creator_name} (+{added} new, {total} total)"
    subprocess.run(["git", "add", str(archive_dir), str(archive_dir.parent / "CATALOG.md")], cwd=repo_root, check=True)
    status = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=repo_root)
    if status.returncode == 0:
        console.print("[yellow]No archive metadata changes to commit.[/yellow]")
        return
    subprocess.run(["git", "commit", "-m", msg], cwd=repo_root, check=True)
    console.print(f"[green]Committed archive changes:[/green] {msg}")


def cmd_parse(args: argparse.Namespace) -> int:
    """Parse a single Bilibili video page (convry/bili/one equivalent)."""
    cfg = _build_browser_config(args)
    with BiliHeadlessPlugin(browser_config=cfg) as plugin:
        item = plugin.parse_video(args.url)

    if args.json:
        print(json.dumps(item.to_dict(), ensure_ascii=False, indent=2))
    else:
        table = Table(title=f"Bilibili Video: {item.bvid or 'Unknown'}")
        table.add_column("Field", style="cyan", no_wrap=True)
        table.add_column("Value", style="white")
        table.add_row("Title", item.title)
        table.add_row("URL", item.url)
        table.add_row("UP主", f"{item.owner_name} (UID: {item.owner_mid})" if item.owner_mid else item.owner_name)
        table.add_row("Duration", item.duration_fmt)
        table.add_row("Published", item.pubdate or "-")
        table.add_row("Views / Likes", f"{item.views or '-'} / {item.likes or '-'}")
        if item.series:
            table.add_row("Series", item.series)
        if item.tags:
            table.add_row("Tags", ", ".join(item.tags[:10]))
        if item.parts:
            table.add_row("Parts (分P)", str(len(item.parts)))
        if item.streams:
            qualities = ", ".join(dict.fromkeys(s.description for s in item.streams))
            table.add_row("Streams", qualities)
        console.print(table)

    if args.download:
        downloader = VideoDownloader()
        dl_opts = DownloadOptions(
            output_dir=Path(args.out),
            audio_only=args.audio_only,
            write_subtitles=not args.no_subs,
            cookies_file=args.cookies,
            dry_run=args.dry_run,
        )
        res = downloader.download_url(item.url, dl_opts, bvid=item.bvid)
        if args.dry_run:
            console.print(f"[cyan]Dry-run command:[/cyan] {' '.join(res.command)}")
        elif res.success:
            console.print(f"[green]Downloaded to {args.out}[/green]")
        else:
            console.print(f"[red]Download failed:[/red] {res.error}")
            return 1
    return 0


def cmd_export(args: argparse.Namespace) -> int:
    """Batch export a Bilibili UP主's homepage videos into archives/."""
    cfg = _build_browser_config(args)
    scrape_opts = ScrapeOptions(
        max_pages=args.max_pages,
        limit=args.limit,
        keyword=args.keyword,
        min_duration_sec=args.min_duration,
        delay_sec=args.delay,
    )
    with BiliHeadlessPlugin(browser_config=cfg, archives_dir=args.archives_dir) as plugin:
        result = plugin.export_creator(args.space_url, options=scrape_opts)

    console.print(f"[green]Archive synced:[/green] {result.archive_dir}")
    console.print(
        f"  UP主: [bold]{result.creator.name}[/bold] (UID: {result.creator.mid})\n"
        f"  Total archived: {result.total_videos} (+{result.added_count} added, {result.updated_count} updated)\n"
        f"  JSON:    {result.index_path}\n"
        f"  CSV:     {result.csv_path}\n"
        f"  README:  {result.readme_path}\n"
        f"  Catalog: {result.catalog_path}"
    )

    if args.commit:
        _git_commit_archive(
            result.archive_dir,
            result.creator.name,
            result.added_count,
            result.total_videos,
        )
    return 0


def cmd_download(args: argparse.Namespace) -> int:
    """Download public videos from an archived UP主 directory."""
    cfg = _build_browser_config(args)
    plugin = BiliHeadlessPlugin(browser_config=cfg, archives_dir=args.archives_dir)
    results = plugin.download_archive(
        args.archive_dir,
        limit=args.limit,
        only_pending=not args.all,
        audio_only=args.audio_only,
        write_subtitles=not args.no_subs,
        dry_run=args.dry_run,
    )
    if not results:
        console.print("[yellow]No pending videos to download.[/yellow]")
        return 0

    ok = 0
    for r in results:
        if args.dry_run:
            console.print(f"[cyan]DRY-RUN[/cyan] {r.bvid}: {' '.join(r.command)}")
            ok += 1
        elif r.success:
            console.print(f"[green]OK[/green] {r.bvid} ({r.url})")
            ok += 1
        else:
            console.print(f"[red]FAILED[/red] {r.bvid}: {r.error}")

    console.print(f"Finished: {ok}/{len(results)} succeeded.")
    return 0 if ok == len(results) else 1


def cmd_list(args: argparse.Namespace) -> int:
    """List all archived UP主 catalogs."""
    manager = ArchiveManager(args.archives_dir)
    entries = manager.list_archives()
    if not entries:
        console.print("[yellow]No archives found yet. Run `bili-archive export <space_url>` first.[/yellow]")
        return 0

    table = Table(title="Archived Bilibili Creators")
    table.add_column("UP主", style="cyan")
    table.add_column("UID", style="magenta")
    table.add_column("Videos", justify="right", style="green")
    table.add_column("Last Synced (UTC)")
    table.add_column("Directory")
    for e in entries:
        table.add_row(
            str(e["name"]),
            str(e["mid"]),
            str(e["total_archived"]),
            str(e["synced_at"]),
            str(e["dir_name"]),
        )
    console.print(table)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bili-archive",
        description="Standalone headless browser plugin for Bilibili video parsing, batch export, and archiving.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Common browser flags helper
    def add_browser_flags(p: argparse.ArgumentParser) -> None:
        p.add_argument("--cookies", help="Path to cookies.txt (Netscape) or cookies.json for authenticated access.")
        p.add_argument("--proxy", help="Optional HTTP/SOCKS5 proxy URL.")
        p.add_argument("--headed", action="store_true", help="Run Chromium in headed mode instead of headless.")
        p.add_argument("--timeout", type=int, default=30, help="Page navigation timeout in seconds (default: 30).")

    # parse
    p_parse = subparsers.add_parser("parse", help="Parse a single Bilibili video URL or BV ID.")
    p_parse.add_argument("url", help="Bilibili video URL, b23.tv link, or BV ID.")
    p_parse.add_argument("--json", action="store_true", help="Output structured JSON.")
    p_parse.add_argument("--download", action="store_true", help="Download the video using yt-dlp.")
    p_parse.add_argument("--out", default="downloads", help="Output directory when --download is set.")
    p_parse.add_argument("--audio-only", action="store_true", help="Extract audio only (m4a).")
    p_parse.add_argument("--no-subs", action="store_true", help="Skip downloading subtitles.")
    p_parse.add_argument("--dry-run", action="store_true", help="Print yt-dlp command without downloading.")
    add_browser_flags(p_parse)
    p_parse.set_defaults(func=cmd_parse)

    # export
    p_export = subparsers.add_parser("export", help="Batch export & archive a Bilibili UP主's videos.")
    p_export.add_argument("space_url", help="UP主 homepage URL (e.g. https://space.bilibili.com/123456) or UID.")
    p_export.add_argument("--max-pages", type=int, default=10, help="Maximum video pages to scrape (default: 10).")
    p_export.add_argument("--limit", type=int, default=None, help="Maximum number of videos to export.")
    p_export.add_argument("--keyword", default=None, help="Only include videos matching keyword in title/description.")
    p_export.add_argument("--min-duration", type=int, default=0, help="Minimum video duration in seconds.")
    p_export.add_argument("--delay", type=float, default=1.5, help="Delay between page flips in seconds (default: 1.5).")
    p_export.add_argument("--archives-dir", default="archives", help="Root archive directory (default: archives).")
    p_export.add_argument("--commit", action="store_true", help="Automatically git-add and git-commit archive updates.")
    add_browser_flags(p_export)
    p_export.set_defaults(func=cmd_export)

    # download
    p_dl = subparsers.add_parser("download", help="Batch download videos from an exported UP主 archive.")
    p_dl.add_argument("archive_dir", help="Path to an archive directory (e.g. archives/UPName_123456).")
    p_dl.add_argument("--limit", type=int, default=None, help="Limit number of videos to download.")
    p_dl.add_argument("--all", action="store_true", help="Include already-marked downloaded videos.")
    p_dl.add_argument("--audio-only", action="store_true", help="Download audio only (m4a).")
    p_dl.add_argument("--no-subs", action="store_true", help="Skip subtitle download.")
    p_dl.add_argument("--dry-run", action="store_true", help="Preview yt-dlp commands without downloading.")
    p_dl.add_argument("--archives-dir", default="archives", help="Root archive directory.")
    add_browser_flags(p_dl)
    p_dl.set_defaults(func=cmd_download)

    # list
    p_list = subparsers.add_parser("list", help="List all archived UP主 catalogs.")
    p_list.add_argument("--archives-dir", default="archives", help="Root archive directory (default: archives).")
    p_list.set_defaults(func=cmd_list)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
