"""Standalone headless browser plugin for Bilibili video parsing, batch export, and archiving."""

from .archiver import ArchiveManager, ArchiveSyncResult
from .browser import BrowserConfig, HeadlessBrowserSession
from .downloader import DownloadOptions, DownloadResult, VideoDownloader
from .models import CreatorProfile, StreamFormat, VideoItem, VideoPart
from .parser import VideoParser, normalize_video_url
from .plugin import BiliHeadlessPlugin
from .space_scraper import ScrapeOptions, SpaceScraper, normalize_space_url

__all__ = [
    "ArchiveManager",
    "ArchiveSyncResult",
    "BiliHeadlessPlugin",
    "BrowserConfig",
    "CreatorProfile",
    "DownloadOptions",
    "DownloadResult",
    "HeadlessBrowserSession",
    "ScrapeOptions",
    "SpaceScraper",
    "StreamFormat",
    "VideoDownloader",
    "VideoItem",
    "VideoPart",
    "VideoParser",
    "normalize_space_url",
    "normalize_video_url",
]

__version__ = "0.1.0"
