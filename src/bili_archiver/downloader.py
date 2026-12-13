"""Public non-DRM video, audio, and subtitle downloader powered by yt-dlp."""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from .models import VideoItem


@dataclass
class DownloadOptions:
    """Configuration for downloading public Bilibili tutorial media and subtitles."""

    output_dir: Path = Path("downloads")
    subtitles_dir: Path | None = None
    quality: str = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
    audio_only: bool = False
    write_subtitles: bool = True
    subtitle_langs: str = "zh-CN,zh-Hans,ai-zh,en"
    cookies_file: str | Path | None = None
    dry_run: bool = False


@dataclass
class DownloadResult:
    """Outcome of a single download attempt."""

    url: str
    bvid: str = ""
    success: bool = False
    command: list[str] = field(default_factory=list)
    returncode: int = 0
    error: str = ""


class VideoDownloader:
    """Wrapper around yt-dlp for archiving public Bilibili educational videos."""

    def __init__(self, yt_dlp_bin: str | None = None) -> None:
        self.yt_dlp_bin = yt_dlp_bin or shutil.which("yt-dlp") or "yt-dlp"

    def build_command(self, url: str, options: DownloadOptions) -> list[str]:
        """Construct the yt-dlp CLI invocation for a given video URL."""
        out_dir = Path(options.output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        template = str(out_dir / "%(upload_date>%Y-%m-%d)s_%(id)s_%(title).80s.%(ext)s")

        cmd = [
            self.yt_dlp_bin,
            "--no-overwrites",
            "--continue",
            "--output",
            template,
        ]

        if options.audio_only:
            cmd.extend(["-x", "--audio-format", "m4a"])
        else:
            cmd.extend(["-f", options.quality, "--merge-output-format", "mp4"])

        if options.write_subtitles:
            cmd.extend(
                [
                    "--write-subs",
                    "--write-auto-subs",
                    "--sub-langs",
                    options.subtitle_langs,
                    "--convert-subs",
                    "srt",
                ]
            )
            if options.subtitles_dir is not None:
                sub_dir = Path(options.subtitles_dir)
                sub_dir.mkdir(parents=True, exist_ok=True)
                cmd.extend(["-P", f"subtitle:{sub_dir}"])

        if options.cookies_file:
            cmd.extend(["--cookies", str(options.cookies_file)])

        cmd.append(url)
        return cmd

    def download_url(
        self,
        url: str,
        options: DownloadOptions,
        bvid: str = "",
    ) -> DownloadResult:
        """Download a single public Bilibili video (or preview command in dry_run mode)."""
        cmd = self.build_command(url, options)
        if options.dry_run:
            return DownloadResult(url=url, bvid=bvid, success=True, command=cmd, returncode=0)

        proc = subprocess.run(cmd, capture_output=True, text=True)
        return DownloadResult(
            url=url,
            bvid=bvid,
            success=proc.returncode == 0,
            command=cmd,
            returncode=proc.returncode,
            error=proc.stderr.strip() if proc.returncode != 0 else "",
        )

    def download_items(
        self,
        items: list[VideoItem],
        options: DownloadOptions,
    ) -> list[DownloadResult]:
        """Batch download a list of VideoItems."""
        results: list[DownloadResult] = []
        for item in items:
            res = self.download_url(item.url, options=options, bvid=item.bvid)
            if res.success and not options.dry_run:
                item.downloaded = True
            results.append(res)
        return results
