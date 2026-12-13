"""Unit tests for archive generation, incremental sync, checkbox preservation, and CLI."""

from pathlib import Path

from bili_archiver.archiver import ArchiveManager
from bili_archiver.cli import main
from bili_archiver.downloader import DownloadOptions, VideoDownloader
from bili_archiver.models import CreatorProfile, VideoItem


def test_archive_sync_and_preserve_checkboxes(tmp_path: Path) -> None:
    manager = ArchiveManager(tmp_path / "archives")
    creator = CreatorProfile(
        mid="12345",
        name="算法教学 UP",
        space_url="https://space.bilibili.com/12345",
        sign="专注算法与数据结构",
    )
    v1 = VideoItem(
        bvid="BV1xx411c701",
        title="第1课：动态规划基础",
        url="https://www.bilibili.com/video/BV1xx411c701/",
        duration_sec=600,
        pubdate="2025-01-01",
        pubdate_ts=1735689600,
        views=10000,
        series="动态规划专题",
    )
    v2 = VideoItem(
        bvid="BV1xx411c702",
        title="第2课：背包问题精讲",
        url="https://www.bilibili.com/video/BV1xx411c702/",
        duration_sec=900,
        pubdate="2025-01-02",
        pubdate_ts=1735776000,
        views=12000,
        series="动态规划专题",
    )

    first = manager.sync_archive(creator, [v1, v2])
    assert first.added_count == 2
    assert first.total_videos == 2
    assert first.index_path.exists()
    assert first.csv_path.exists()
    assert first.readme_path.exists()
    assert first.catalog_path.exists()
    assert (first.archive_dir / "media" / ".gitkeep").exists()

    # Simulate user checking off v1 in README.md
    readme_text = first.readme_path.read_text(encoding="utf-8")
    readme_text = readme_text.replace(
        "- [ ] [第1课：动态规划基础]",
        "- [x] [第1课：动态规划基础]",
    )
    first.readme_path.write_text(readme_text, encoding="utf-8")

    # Sync again with a new video v3
    v3 = VideoItem(
        bvid="BV1xx411c703",
        title="第3课：区间DP",
        url="https://www.bilibili.com/video/BV1xx411c703/",
        duration_sec=800,
        pubdate="2025-01-03",
        pubdate_ts=1735862400,
        views=8000,
        series="动态规划专题",
    )
    second = manager.sync_archive(creator, [v2, v3])
    assert second.added_count == 1
    assert second.updated_count == 1
    assert second.total_videos == 3

    # Verify v1 remained completed in both index.json and README.md
    _, reloaded = manager.load_archive(second.archive_dir)
    by_bvid = {v.bvid: v for v in reloaded}
    assert by_bvid["BV1xx411c701"].completed is True
    assert by_bvid["BV1xx411c703"].completed is False

    # Verify CLI list & dry-run download work against this archive
    assert main(["list", "--archives-dir", str(tmp_path / "archives")]) == 0
    assert (
        main(
            [
                "download",
                str(second.archive_dir),
                "--limit",
                "1",
                "--dry-run",
                "--archives-dir",
                str(tmp_path / "archives"),
            ]
        )
        == 0
    )


def test_downloader_build_command(tmp_path: Path) -> None:
    dl = VideoDownloader(yt_dlp_bin="yt-dlp")
    cmd = dl.build_command(
        "https://www.bilibili.com/video/BV1xx411c701/",
        DownloadOptions(
            output_dir=tmp_path / "media",
            subtitles_dir=tmp_path / "notes" / "subtitles",
            audio_only=False,
            write_subtitles=True,
        ),
    )
    assert cmd[0] == "yt-dlp"
    assert "--write-subs" in cmd
    assert "https://www.bilibili.com/video/BV1xx411c701/" == cmd[-1]
