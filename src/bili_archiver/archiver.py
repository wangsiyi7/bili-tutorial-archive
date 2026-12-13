"""Archive organizer and incremental synchronization manager for Bilibili tutorials."""

from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .models import CreatorProfile, VideoItem

CHECKBOX_BVID_RE = re.compile(r"^\s*-\s*\[([ xX])\]\s+.*?(BV[0-9A-Za-z]{10})", re.MULTILINE)


def sanitize_dirname(name: str, fallback: str = "creator") -> str:
    """Create a filesystem-safe directory slug preserving Chinese/alphanumeric characters."""
    cleaned = re.sub(r'[\\/:*?"<>|\s]+', "_", name.strip())
    cleaned = re.sub(r"_+", "_", cleaned).strip("_.")
    return cleaned[:60] if cleaned else fallback


@dataclass
class ArchiveSyncResult:
    """Summary of an archive export or incremental sync operation."""

    archive_dir: Path
    creator: CreatorProfile
    total_videos: int
    added_count: int
    updated_count: int
    index_path: Path
    csv_path: Path
    readme_path: Path
    catalog_path: Path


class ArchiveManager:
    """Manages structured per-UP主 archive directories under archives/."""

    def __init__(self, root_dir: str | Path = "archives") -> None:
        self.root_dir = Path(root_dir)
        self.root_dir.mkdir(parents=True, exist_ok=True)

    def resolve_archive_dir(self, creator: CreatorProfile) -> Path:
        """Find existing directory for creator mid, or build a new slugged path."""
        if creator.mid:
            for existing in self.root_dir.iterdir():
                if existing.is_dir() and existing.name.endswith(f"_{creator.mid}"):
                    return existing
        slug = sanitize_dirname(creator.name, fallback="up")
        suffix = f"_{creator.mid}" if creator.mid else ""
        return self.root_dir / f"{slug}{suffix}"

    def sync_archive(
        self,
        creator: CreatorProfile,
        videos: list[VideoItem],
    ) -> ArchiveSyncResult:
        """Create or incrementally update an UP主 archive directory."""
        archive_dir = self.resolve_archive_dir(creator)
        archive_dir.mkdir(parents=True, exist_ok=True)
        notes_dir = archive_dir / "notes"
        media_dir = archive_dir / "media"
        notes_dir.mkdir(exist_ok=True)
        media_dir.mkdir(exist_ok=True)

        gitkeep = media_dir / ".gitkeep"
        if not gitkeep.exists():
            gitkeep.write_text("", encoding="utf-8")

        notes_readme = notes_dir / "README.md"
        if not notes_readme.exists():
            notes_readme.write_text(
                f"# {creator.name} — 学习笔记与字幕\n\n"
                "在此目录存放课程笔记（Markdown）与提取的字幕文件（`.srt` / `.vtt`）。\n",
                encoding="utf-8",
            )

        index_path = archive_dir / "index.json"
        csv_path = archive_dir / "videos.csv"
        readme_path = archive_dir / "README.md"

        # Load existing archive state and completed checkboxes from README.md
        existing_map: dict[str, VideoItem] = {}
        if index_path.exists():
            existing_map = self._load_existing_videos(index_path)

        checked_bvids = self._extract_checked_bvids(readme_path)

        added_count = 0
        updated_count = 0

        for v in videos:
            if not v.bvid:
                continue
            if v.bvid in existing_map:
                old = existing_map[v.bvid]
                # Preserve user-curated flags and richer metadata
                v.downloaded = v.downloaded or old.downloaded
                v.completed = v.completed or old.completed or (v.bvid in checked_bvids)
                v.note_file = v.note_file or old.note_file
                if not v.series and old.series:
                    v.series = old.series
                if not v.tags and old.tags:
                    v.tags = old.tags
                if not v.parts and old.parts:
                    v.parts = old.parts
                existing_map[v.bvid] = v
                updated_count += 1
            else:
                if v.bvid in checked_bvids:
                    v.completed = True
                existing_map[v.bvid] = v
                added_count += 1

        # Apply any manual checkboxes to retained older items too
        for bvid, item in existing_map.items():
            if bvid in checked_bvids:
                item.completed = True

        # Sort newest first by pubdate_ts (or pubdate string fallback)
        merged_videos = sorted(
            existing_map.values(),
            key=lambda x: (x.pubdate_ts or 0, x.pubdate, x.bvid),
            reverse=True,
        )

        synced_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        creator.total_videos = max(creator.total_videos, len(merged_videos))

        # 1. Write index.json
        manifest: dict[str, Any] = {
            "schema_version": "1.0",
            "synced_at": synced_at,
            "creator": creator.to_dict(),
            "total_archived": len(merged_videos),
            "videos": [v.to_dict() for v in merged_videos],
        }
        index_path.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        # 2. Write videos.csv (UTF-8 with BOM for Excel compatibility)
        self._write_csv(csv_path, merged_videos)

        # 3. Write README.md
        self._write_readme(readme_path, creator, merged_videos, synced_at)

        # 4. Update global archives/CATALOG.md
        catalog_path = self.rebuild_catalog()

        return ArchiveSyncResult(
            archive_dir=archive_dir,
            creator=creator,
            total_videos=len(merged_videos),
            added_count=added_count,
            updated_count=updated_count,
            index_path=index_path,
            csv_path=csv_path,
            readme_path=readme_path,
            catalog_path=catalog_path,
        )

    def load_archive(self, archive_dir: str | Path) -> tuple[CreatorProfile, list[VideoItem]]:
        """Load creator profile and video list from an archive directory."""
        index_path = Path(archive_dir) / "index.json"
        if not index_path.exists():
            raise FileNotFoundError(f"Archive index not found: {index_path}")
        data = json.loads(index_path.read_text(encoding="utf-8"))
        creator = CreatorProfile.from_dict(data.get("creator") or {})
        videos = [VideoItem.from_dict(v) for v in data.get("videos") or []]
        return creator, videos

    def list_archives(self) -> list[dict[str, Any]]:
        """List all archived UP主 directories and their summary metadata."""
        entries: list[dict[str, Any]] = []
        if not self.root_dir.exists():
            return entries
        for child in sorted(self.root_dir.iterdir()):
            index_path = child / "index.json"
            if not child.is_dir() or not index_path.exists():
                continue
            try:
                data = json.loads(index_path.read_text(encoding="utf-8"))
                creator = data.get("creator") or {}
                entries.append(
                    {
                        "dir_name": child.name,
                        "path": str(child),
                        "name": creator.get("name", child.name),
                        "mid": creator.get("mid", ""),
                        "space_url": creator.get("space_url", ""),
                        "total_archived": data.get("total_archived", len(data.get("videos") or [])),
                        "synced_at": data.get("synced_at", ""),
                    }
                )
            except Exception:
                continue
        return entries

    def rebuild_catalog(self) -> Path:
        """Generate archives/CATALOG.md indexing every archived UP主."""
        catalog_path = self.root_dir / "CATALOG.md"
        entries = self.list_archives()
        lines = [
            "# Bilibili 教学内容归档总目录",
            "",
            f"> 共归档 **{len(entries)}** 位 UP 主的作品索引。大体积视频默认保存在各自的 `media/` 目录（不入 Git）。",
            "",
            "| UP 主 | UID | 已归档视频数 | 最近同步 (UTC) | 本地索引 |",
            "| :--- | :--- | :---: | :--- | :--- |",
        ]
        for e in entries:
            name = e["name"]
            mid = e["mid"] or "-"
            space_url = e["space_url"]
            up_link = f"[{name}]({space_url})" if space_url else name
            local_link = f"[查看目录](./{e['dir_name']}/README.md)"
            lines.append(
                f"| {up_link} | `{mid}` | {e['total_archived']} | {e['synced_at'] or '-'} | {local_link} |"
            )
        lines.append("")
        catalog_path.write_text("\n".join(lines), encoding="utf-8")
        return catalog_path

    @staticmethod
    def _load_existing_videos(index_path: Path) -> dict[str, VideoItem]:
        try:
            data = json.loads(index_path.read_text(encoding="utf-8"))
            return {
                item.bvid: item
                for item in (VideoItem.from_dict(v) for v in data.get("videos") or [])
                if item.bvid
            }
        except Exception:
            return {}

    @staticmethod
    def _extract_checked_bvids(readme_path: Path) -> set[str]:
        if not readme_path.exists():
            return set()
        text = readme_path.read_text(encoding="utf-8", errors="ignore")
        checked: set[str] = set()
        for match in CHECKBOX_BVID_RE.finditer(text):
            if match.group(1).lower() == "x":
                checked.add(match.group(2))
        return checked

    @staticmethod
    def _write_csv(csv_path: Path, videos: list[VideoItem]) -> None:
        fieldnames = [
            "bvid",
            "title",
            "url",
            "duration_fmt",
            "duration_sec",
            "pubdate",
            "views",
            "series",
            "tags",
            "downloaded",
            "completed",
        ]
        with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for v in videos:
                writer.writerow(
                    {
                        "bvid": v.bvid,
                        "title": v.title,
                        "url": v.url,
                        "duration_fmt": v.duration_fmt,
                        "duration_sec": v.duration_sec,
                        "pubdate": v.pubdate,
                        "views": v.views if v.views is not None else "",
                        "series": v.series,
                        "tags": ";".join(v.tags),
                        "downloaded": "yes" if v.downloaded else "no",
                        "completed": "yes" if v.completed else "no",
                    }
                )

    @staticmethod
    def _write_readme(
        readme_path: Path,
        creator: CreatorProfile,
        videos: list[VideoItem],
        synced_at: str,
    ) -> None:
        completed_count = sum(1 for v in videos if v.completed)
        lines = [
            f"# {creator.name} — 教学作品归档",
            "",
            f"- **UP 主主页**: [{creator.space_url}]({creator.space_url})",
            f"- **UID**: `{creator.mid}`",
            f"- **已归档作品数**: {len(videos)}",
            f"- **学习进度**: {completed_count} / {len(videos)}",
            f"- **最近同步时间**: `{synced_at}`",
        ]
        if creator.sign:
            lines.append(f"- **简介**: {creator.sign}")
        lines.extend(
            [
                "",
                "## 文件结构",
                "",
                "- `index.json`: 完整结构化元数据（供脚本与增量同步使用）",
                "- `videos.csv`: 表格导出（支持 Excel 直接打开）",
                "- `notes/`: 课程笔记与字幕文件（纳入 Git 版本管理）",
                "- `media/`: 本地下载的音视频文件（已 `.gitignore` 排除，避免超出 GitHub 100MB 限制）",
                "",
                "## 学习清单",
                "",
            ]
        )

        # Group by series if present
        grouped: dict[str, list[VideoItem]] = {}
        for v in videos:
            group_name = v.series.strip() or "全部作品"
            grouped.setdefault(group_name, []).append(v)

        for group_name, group_videos in grouped.items():
            if len(grouped) > 1 or group_name != "全部作品":
                lines.append(f"### {group_name} ({len(group_videos)})")
                lines.append("")
            for v in group_videos:
                mark = "x" if v.completed else " "
                meta_parts = [f"`{v.bvid}`"]
                if v.duration_fmt != "00:00":
                    meta_parts.append(v.duration_fmt)
                if v.pubdate:
                    meta_parts.append(v.pubdate)
                if v.views is not None:
                    meta_parts.append(f"{v.views:,} 播放")
                meta = " · ".join(meta_parts)
                safe_title = v.title.replace("[", "\\[").replace("]", "\\]")
                lines.append(f"- [{mark}] [{safe_title}]({v.url}) — {meta}")
            lines.append("")

        readme_path.write_text("\n".join(lines), encoding="utf-8")
