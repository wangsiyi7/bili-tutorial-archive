"""Single Bilibili video parser (headless equivalent of convry.com/video/bili/one)."""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlparse

from .browser import BrowserConfig, HeadlessBrowserSession
from .models import StreamFormat, VideoItem, VideoPart, timestamp_to_iso

BVID_RE = re.compile(r"(BV[0-9A-Za-z]{10})", re.IGNORECASE)
AVID_RE = re.compile(r"\bav(\d+)\b", re.IGNORECASE)


def normalize_video_url(raw: str) -> str:
    """Normalize a Bilibili video URL, BV ID, av ID, or b23.tv short link."""
    text = raw.strip()
    if not text:
        raise ValueError("Video URL or BV ID cannot be empty.")

    if text.startswith(("http://", "https://")):
        parsed = urlparse(text)
        if "b23.tv" in parsed.netloc:
            return text
        m = BVID_RE.search(text)
        if m:
            bvid = "BV" + m.group(1)[2:]
            return f"https://www.bilibili.com/video/{bvid}/"
        return text

    m = BVID_RE.search(text)
    if m:
        bvid = "BV" + m.group(1)[2:]
        return f"https://www.bilibili.com/video/{bvid}/"

    av = AVID_RE.search(text)
    if av:
        return f"https://www.bilibili.com/video/av{av.group(1)}/"

    raise ValueError(f"Unrecognized Bilibili video identifier or URL: {raw}")


def parse_initial_state(
    initial_state: dict[str, Any] | None,
    playinfo: dict[str, Any] | None = None,
    fallback_url: str = "",
) -> VideoItem:
    """Convert Bilibili's window.__INITIAL_STATE__ and __playinfo__ into a VideoItem."""
    state = initial_state or {}
    video_data = state.get("videoData") or {}

    bvid = str(video_data.get("bvid") or state.get("bvid") or "")
    if not bvid and fallback_url:
        m = BVID_RE.search(fallback_url)
        if m:
            bvid = "BV" + m.group(1)[2:]

    url = f"https://www.bilibili.com/video/{bvid}/" if bvid else fallback_url
    owner = video_data.get("owner") or {}
    stat = video_data.get("stat") or {}
    pubdate_ts = video_data.get("pubdate")

    # Multi-part episodes (分P)
    parts: list[VideoPart] = []
    for idx, p in enumerate(video_data.get("pages") or [], start=1):
        page_num = int(p.get("page") or idx)
        part_url = f"{url}?p={page_num}" if url else ""
        parts.append(
            VideoPart(
                page=page_num,
                cid=p.get("cid"),
                title=str(p.get("part") or f"P{page_num}"),
                duration_sec=int(p.get("duration") or 0),
                url=part_url,
            )
        )

    # Tags
    tags: list[str] = []
    for t in state.get("tags") or []:
        if isinstance(t, dict) and t.get("tag_name"):
            tags.append(str(t["tag_name"]))
        elif isinstance(t, str):
            tags.append(t)

    # Collection / Series (合集)
    series = ""
    ugc_season = video_data.get("ugc_season")
    if isinstance(ugc_season, dict) and ugc_season.get("title"):
        series = str(ugc_season["title"])

    # Available stream formats from __playinfo__
    streams = parse_playinfo_streams(playinfo)

    cover = str(video_data.get("pic") or "")
    if cover.startswith("//"):
        cover = "https:" + cover

    return VideoItem(
        bvid=bvid,
        aid=video_data.get("aid"),
        cid=video_data.get("cid"),
        title=str(video_data.get("title") or "").strip(),
        url=url,
        description=str(video_data.get("desc") or "").strip(),
        duration_sec=int(video_data.get("duration") or 0),
        pubdate=timestamp_to_iso(pubdate_ts),
        pubdate_ts=int(pubdate_ts) if pubdate_ts else None,
        views=stat.get("view"),
        likes=stat.get("like"),
        favorites=stat.get("favorite"),
        coins=stat.get("coin"),
        cover_url=cover,
        owner_name=str(owner.get("name") or ""),
        owner_mid=str(owner.get("mid") or ""),
        series=series,
        tags=tags,
        parts=parts,
        streams=streams,
    )


def parse_playinfo_streams(playinfo: dict[str, Any] | None) -> list[StreamFormat]:
    """Extract available stream metadata (quality, resolution, codecs) from __playinfo__."""
    if not isinstance(playinfo, dict):
        return []
    data = playinfo.get("data") or playinfo.get("result") or {}
    if not isinstance(data, dict):
        return []

    quality_ids = data.get("accept_quality") or []
    quality_descs = data.get("accept_description") or []
    desc_map = {
        int(qid): str(desc)
        for qid, desc in zip(quality_ids, quality_descs)
    }

    streams: list[StreamFormat] = []
    seen: set[tuple[int, str]] = set()

    dash = data.get("dash") or {}
    for v in dash.get("video") or []:
        qid = int(v.get("id") or 0)
        codecs = str(v.get("codecs") or "")
        key = (qid, codecs)
        if key in seen:
            continue
        seen.add(key)
        streams.append(
            StreamFormat(
                quality_id=qid,
                description=desc_map.get(qid, f"QN {qid}"),
                width=v.get("width"),
                height=v.get("height"),
                codecs=codecs,
                bandwidth=v.get("bandwidth"),
                stream_type="dash",
            )
        )

    if not streams and quality_ids:
        for qid, desc in zip(quality_ids, quality_descs):
            streams.append(
                StreamFormat(
                    quality_id=int(qid),
                    description=str(desc),
                    stream_type="durl",
                )
            )

    return streams


class VideoParser:
    """Headless browser parser for single Bilibili video pages."""

    def __init__(self, browser_config: BrowserConfig | None = None) -> None:
        self.browser_config = browser_config or BrowserConfig()

    def parse(
        self,
        url_or_bvid: str,
        session: HeadlessBrowserSession | None = None,
    ) -> VideoItem:
        """Open a Bilibili video page in headless Chromium and extract structured metadata."""
        target_url = normalize_video_url(url_or_bvid)
        if session is not None:
            return self._parse_with_session(target_url, session)
        with HeadlessBrowserSession(self.browser_config) as owned_session:
            return self._parse_with_session(target_url, owned_session)

    def _parse_with_session(
        self,
        target_url: str,
        session: HeadlessBrowserSession,
    ) -> VideoItem:
        page = session.new_page()
        try:
            page.goto(target_url, wait_until="domcontentloaded")
            try:
                page.wait_for_function(
                    "() => Boolean(window.__INITIAL_STATE__ && window.__INITIAL_STATE__.videoData)",
                    timeout=min(10_000, self.browser_config.timeout_ms),
                )
            except Exception:
                # Fallback to DOM extraction if __INITIAL_STATE__ wasn't hydrated in time
                pass

            payload = page.evaluate(
                """() => ({
                    url: window.location.href,
                    title: document.querySelector('h1.video-title')?.textContent?.trim()
                        || document.querySelector('meta[property="og:title"]')?.getAttribute('content')
                        || document.title,
                    description: document.querySelector('meta[name="description"]')?.getAttribute('content') || '',
                    initialState: window.__INITIAL_STATE__ || null,
                    playinfo: window.__playinfo__ || null
                })"""
            )

            item = parse_initial_state(
                payload.get("initialState"),
                payload.get("playinfo"),
                fallback_url=payload.get("url") or target_url,
            )
            if not item.title and payload.get("title"):
                item.title = str(payload["title"]).replace("_哔哩哔哩_bilibili", "").strip()
            if not item.description and payload.get("description"):
                item.description = str(payload["description"]).strip()
            return item
        finally:
            page.close()
