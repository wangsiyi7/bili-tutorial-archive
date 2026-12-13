"""Core data models for Bilibili video metadata, creator profiles, and archive manifests."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


def format_duration(seconds: int | None) -> str:
    """Format duration in seconds into MM:SS or HH:MM:SS."""
    if not seconds or seconds <= 0:
        return "00:00"
    total = int(seconds)
    hours, rem = divmod(total, 3600)
    minutes, secs = divmod(rem, 60)
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def parse_duration_text(text: str | int | None) -> int:
    """Parse duration string like '12:34' or '1:02:03' into seconds."""
    if text is None:
        return 0
    if isinstance(text, (int, float)):
        return max(0, int(text))
    cleaned = str(text).strip()
    if not cleaned:
        return 0
    if cleaned.isdigit():
        return int(cleaned)
    parts = cleaned.split(":")
    try:
        nums = [int(p) for p in parts]
    except ValueError:
        return 0
    if len(nums) == 2:
        return nums[0] * 60 + nums[1]
    if len(nums) == 3:
        return nums[0] * 3600 + nums[1] * 60 + nums[2]
    return 0


def timestamp_to_iso(ts: int | float | str | None) -> str:
    """Convert Unix timestamp or date string into YYYY-MM-DD."""
    if ts is None or ts == "":
        return ""
    if isinstance(ts, str):
        s = ts.strip()
        if not s.isdigit():
            return s
        ts = int(s)
    try:
        dt = datetime.fromtimestamp(float(ts), tz=timezone.utc)
        return dt.strftime("%Y-%m-%d")
    except (ValueError, OSError, OverflowError):
        return ""


@dataclass
class VideoPart:
    """Represents a single episode/part (分P) within a multi-part Bilibili video."""

    page: int
    cid: int | None = None
    title: str = ""
    duration_sec: int = 0
    url: str = ""

    @property
    def duration_fmt(self) -> str:
        return format_duration(self.duration_sec)

    def to_dict(self) -> dict[str, Any]:
        return {
            "page": self.page,
            "cid": self.cid,
            "title": self.title,
            "duration_sec": self.duration_sec,
            "duration_fmt": self.duration_fmt,
            "url": self.url,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> VideoPart:
        return cls(
            page=int(data.get("page", 1)),
            cid=data.get("cid"),
            title=str(data.get("title", "")),
            duration_sec=int(data.get("duration_sec", 0)),
            url=str(data.get("url", "")),
        )


@dataclass
class StreamFormat:
    """Describes an available media stream quality discovered on the video page."""

    quality_id: int
    description: str
    width: int | None = None
    height: int | None = None
    codecs: str = ""
    bandwidth: int | None = None
    stream_type: str = "dash"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> StreamFormat:
        return cls(
            quality_id=int(data.get("quality_id", 0)),
            description=str(data.get("description", "")),
            width=data.get("width"),
            height=data.get("height"),
            codecs=str(data.get("codecs", "")),
            bandwidth=data.get("bandwidth"),
            stream_type=str(data.get("stream_type", "dash")),
        )


@dataclass
class VideoItem:
    """Normalized representation of a Bilibili video for both single parsing and batch archiving."""

    bvid: str
    title: str
    url: str
    aid: int | None = None
    cid: int | None = None
    description: str = ""
    duration_sec: int = 0
    pubdate: str = ""
    pubdate_ts: int | None = None
    views: int | None = None
    likes: int | None = None
    favorites: int | None = None
    coins: int | None = None
    cover_url: str = ""
    owner_name: str = ""
    owner_mid: str = ""
    series: str = ""
    tags: list[str] = field(default_factory=list)
    parts: list[VideoPart] = field(default_factory=list)
    streams: list[StreamFormat] = field(default_factory=list)
    downloaded: bool = False
    completed: bool = False
    note_file: str = ""

    @property
    def duration_fmt(self) -> str:
        return format_duration(self.duration_sec)

    def to_dict(self) -> dict[str, Any]:
        return {
            "bvid": self.bvid,
            "aid": self.aid,
            "cid": self.cid,
            "title": self.title,
            "url": self.url,
            "description": self.description,
            "duration_sec": self.duration_sec,
            "duration_fmt": self.duration_fmt,
            "pubdate": self.pubdate,
            "pubdate_ts": self.pubdate_ts,
            "views": self.views,
            "likes": self.likes,
            "favorites": self.favorites,
            "coins": self.coins,
            "cover_url": self.cover_url,
            "owner_name": self.owner_name,
            "owner_mid": self.owner_mid,
            "series": self.series,
            "tags": list(self.tags),
            "parts": [p.to_dict() for p in self.parts],
            "streams": [s.to_dict() for s in self.streams],
            "downloaded": self.downloaded,
            "completed": self.completed,
            "note_file": self.note_file,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> VideoItem:
        return cls(
            bvid=str(data.get("bvid", "")),
            aid=data.get("aid"),
            cid=data.get("cid"),
            title=str(data.get("title", "")),
            url=str(data.get("url", "")),
            description=str(data.get("description", "")),
            duration_sec=int(data.get("duration_sec", 0)),
            pubdate=str(data.get("pubdate", "")),
            pubdate_ts=data.get("pubdate_ts"),
            views=data.get("views"),
            likes=data.get("likes"),
            favorites=data.get("favorites"),
            coins=data.get("coins"),
            cover_url=str(data.get("cover_url", "")),
            owner_name=str(data.get("owner_name", "")),
            owner_mid=str(data.get("owner_mid", "")),
            series=str(data.get("series", "")),
            tags=[str(t) for t in data.get("tags", [])],
            parts=[VideoPart.from_dict(p) for p in data.get("parts", [])],
            streams=[StreamFormat.from_dict(s) for s in data.get("streams", [])],
            downloaded=bool(data.get("downloaded", False)),
            completed=bool(data.get("completed", False)),
            note_file=str(data.get("note_file", "")),
        )


@dataclass
class CreatorProfile:
    """Profile metadata for a Bilibili UP主."""

    mid: str
    name: str
    space_url: str
    sign: str = ""
    avatar_url: str = ""
    total_videos: int = 0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CreatorProfile:
        return cls(
            mid=str(data.get("mid", "")),
            name=str(data.get("name", "")),
            space_url=str(data.get("space_url", "")),
            sign=str(data.get("sign", "")),
            avatar_url=str(data.get("avatar_url", "")),
            total_videos=int(data.get("total_videos", 0)),
        )
