"""Unified standalone headless browser plugin facade."""

from __future__ import annotations

from pathlib import Path

from .archiver import ArchiveManager, ArchiveSyncResult
from .browser import BrowserConfig, HeadlessBrowserSession
from .downloader import DownloadOptions, DownloadResult, VideoDownloader
from .models import CreatorProfile, VideoItem
from .parser import VideoParser
from .space_scraper import ScrapeOptions, SpaceScraper


class BiliHeadlessPlugin:
    """Standalone headless browser plugin combining single-video parsing, batch export, archiving, and downloading.

    Example:
        >>> with BiliHeadlessPlugin(archives_dir="archives") as plugin:
        ...     detail = plugin.parse_video("https://www.bilibili.com/video/BV1xx411c7mD")
        ...     sync = plugin.export_creator("https://space.bilibili.com/123456")
    """

    def __init__(
        self,
        browser_config: BrowserConfig | None = None,
        archives_dir: str | Path = "archives",
        yt_dlp_bin: str | None = None,
    ) -> None:
        self.browser_config = browser_config or BrowserConfig()
        self.archives_dir = Path(archives_dir)
        self._session: HeadlessBrowserSession | None = None
        self.parser = VideoParser(self.browser_config)
        self.scraper = SpaceScraper(self.browser_config)
        self.archiver = ArchiveManager(self.archives_dir)
        self.downloader = VideoDownloader(yt_dlp_bin=yt_dlp_bin)

    def __enter__(self) -> BiliHeadlessPlugin:
        self._session = HeadlessBrowserSession(self.browser_config)
        self._session.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()

    def close(self) -> None:
        """Close the shared headless browser session if open."""
        if self._session is not None:
            self._session.close()
            self._session = None

    def parse_video(self, url_or_bvid: str) -> VideoItem:
        """Parse a single Bilibili video page (convry/bili/one core capability)."""
        return self.parser.parse(url_or_bvid, session=self._session)

    def scrape_creator(
        self,
        space_url_or_mid: str,
        options: ScrapeOptions | None = None,
    ) -> tuple[CreatorProfile, list[VideoItem]]:
        """Batch-extract video links and metadata from a Bilibili UP主 homepage."""
        return self.scraper.scrape(
            space_url_or_mid,
            options=options,
            session=self._session,
        )

    def export_creator(
        self,
        space_url_or_mid: str,
        options: ScrapeOptions | None = None,
    ) -> ArchiveSyncResult:
        """Batch-export a Bilibili UP主's videos and organize/sync them into archives/."""
        creator, videos = self.scrape_creator(space_url_or_mid, options=options)
        return self.archiver.sync_archive(creator, videos)

    def download_archive(
        self,
        archive_dir: str | Path,
        *,
        limit: int | None = None,
        only_pending: bool = True,
        audio_only: bool = False,
        write_subtitles: bool = True,
        dry_run: bool = False,
    ) -> list[DownloadResult]:
        """Download public videos from an archived UP主 into its gitignored media/ folder."""
        path = Path(archive_dir)
        creator, videos = self.archiver.load_archive(path)
        targets = [v for v in videos if not v.downloaded] if only_pending else list(videos)
        if limit is not None:
            targets = targets[:limit]

        dl_opts = DownloadOptions(
            output_dir=path / "media",
            subtitles_dir=path / "notes" / "subtitles",
            audio_only=audio_only,
            write_subtitles=write_subtitles,
            cookies_file=self.browser_config.cookies_file,
            dry_run=dry_run,
        )
        results = self.downloader.download_items(targets, dl_opts)
        if not dry_run and any(r.success for r in results):
            self.archiver.sync_archive(creator, videos)
        return results
