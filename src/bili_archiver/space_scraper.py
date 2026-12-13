"""Batch scraper for Bilibili UP主 homepage video lists via headless Chromium."""

from __future__ import annotations

import re
import time
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlparse

from playwright.sync_api import Page, Response

from .browser import BrowserConfig, HeadlessBrowserSession
from .models import CreatorProfile, VideoItem, parse_duration_text, timestamp_to_iso

SPACE_MID_RE = re.compile(r"space\.bilibili\.com/(\d+)", re.IGNORECASE)
BVID_RE = re.compile(r"(BV[0-9A-Za-z]{10})", re.IGNORECASE)


@dataclass
class ScrapeOptions:
    """Options controlling batch export from a Bilibili UP主 homepage."""

    max_pages: int = 10
    limit: int | None = None
    keyword: str | None = None
    min_duration_sec: int = 0
    delay_sec: float = 1.5
    order: str = "pubdate"  # pubdate | click | stow


def normalize_space_url(raw: str) -> tuple[str, str]:
    """Normalize a Bilibili UP主 homepage URL or numeric UID.

    Returns:
        Tuple of (mid, canonical_video_tab_url).
    """
    text = raw.strip()
    if not text:
        raise ValueError("UP主 homepage URL or UID cannot be empty.")

    if text.isdigit():
        mid = text
        return mid, f"https://space.bilibili.com/{mid}/upload/video"

    m = SPACE_MID_RE.search(text)
    if m:
        mid = m.group(1)
        return mid, f"https://space.bilibili.com/{mid}/upload/video"

    parsed = urlparse(text)
    if parsed.netloc and "bilibili.com" in parsed.netloc:
        digits = re.search(r"/(\d+)", parsed.path)
        if digits:
            mid = digits.group(1)
            return mid, f"https://space.bilibili.com/{mid}/upload/video"

    raise ValueError(
        f"Unrecognized Bilibili UP主 homepage URL or UID: {raw}. "
        "Expected e.g. 'https://space.bilibili.com/123456' or '123456'."
    )


def parse_arc_search_payload(
    payload: dict[str, Any],
    owner_mid: str = "",
    owner_name: str = "",
) -> tuple[list[VideoItem], int]:
    """Parse Bilibili's x/space/wbi/arc/search JSON response into VideoItems and total count."""
    if not isinstance(payload, dict) or payload.get("code") not in (0, None):
        return [], 0
    data = payload.get("data") or {}
    vlist = (data.get("list") or {}).get("vlist") or []
    total = int((data.get("page") or {}).get("count") or len(vlist))

    items: list[VideoItem] = []
    for entry in vlist:
        if not isinstance(entry, dict):
            continue
        bvid = str(entry.get("bvid") or "").strip()
        if not bvid:
            continue
        cover = str(entry.get("pic") or "")
        if cover.startswith("//"):
            cover = "https:" + cover
        created_ts = entry.get("created")
        items.append(
            VideoItem(
                bvid=bvid,
                aid=entry.get("aid"),
                title=str(entry.get("title") or "").strip(),
                url=f"https://www.bilibili.com/video/{bvid}/",
                description=str(entry.get("description") or "").strip(),
                duration_sec=parse_duration_text(entry.get("length")),
                pubdate=timestamp_to_iso(created_ts),
                pubdate_ts=int(created_ts) if created_ts else None,
                views=entry.get("play") if isinstance(entry.get("play"), int) else None,
                cover_url=cover,
                owner_name=str(entry.get("author") or owner_name),
                owner_mid=str(entry.get("mid") or owner_mid),
            )
        )
    return items, total


def filter_videos(
    videos: list[VideoItem],
    options: ScrapeOptions,
) -> list[VideoItem]:
    """Deduplicate and apply keyword, duration, and limit filters."""
    seen: set[str] = set()
    filtered: list[VideoItem] = []
    kw = options.keyword.lower().strip() if options.keyword else ""

    for v in videos:
        if not v.bvid or v.bvid in seen:
            continue
        seen.add(v.bvid)
        if options.min_duration_sec > 0 and v.duration_sec < options.min_duration_sec:
            continue
        if kw and kw not in v.title.lower() and kw not in v.description.lower():
            continue
        filtered.append(v)
        if options.limit is not None and len(filtered) >= options.limit:
            break
    return filtered


class SpaceScraper:
    """Headless browser scraper that batch-exports a Bilibili UP主's video catalog."""

    def __init__(self, browser_config: BrowserConfig | None = None) -> None:
        self.browser_config = browser_config or BrowserConfig()

    def scrape(
        self,
        space_url_or_mid: str,
        options: ScrapeOptions | None = None,
        session: HeadlessBrowserSession | None = None,
    ) -> tuple[CreatorProfile, list[VideoItem]]:
        """Scrape creator profile and batch-export videos from the UP主's space."""
        opts = options or ScrapeOptions()
        mid, video_tab_url = normalize_space_url(space_url_or_mid)
        if session is not None:
            return self._scrape_with_session(mid, video_tab_url, opts, session)
        with HeadlessBrowserSession(self.browser_config) as owned_session:
            return self._scrape_with_session(mid, video_tab_url, opts, owned_session)

    def _scrape_with_session(
        self,
        mid: str,
        video_tab_url: str,
        options: ScrapeOptions,
        session: HeadlessBrowserSession,
    ) -> tuple[CreatorProfile, list[VideoItem]]:
        page = session.new_page()
        captured_videos: list[VideoItem] = []
        bvid_to_series: dict[str, str] = {}
        creator_info: dict[str, Any] = {"name": f"UP_{mid}", "sign": "", "avatar": "", "total": 0}

        def handle_response(resp: Response) -> None:
            url = resp.url
            if "x/space/wbi/arc/search" in url or "x/space/arc/search" in url:
                try:
                    data = resp.json()
                    items, total = parse_arc_search_payload(
                        data,
                        owner_mid=mid,
                        owner_name=creator_info["name"],
                    )
                    if items:
                        captured_videos.extend(items)
                    if total > creator_info["total"]:
                        creator_info["total"] = total
                except Exception:
                    pass
            elif "seasons_series" in url:
                try:
                    data = resp.json()
                    items_lists = (data.get("data") or {}).get("items_lists") or {}
                    for group_key in ("seasons_list", "series_list"):
                        for col in items_lists.get(group_key) or []:
                            col_name = str((col.get("meta") or {}).get("name") or "").strip()
                            for arc in col.get("archives") or []:
                                bvid = str(arc.get("bvid") or "").strip()
                                if bvid and col_name:
                                    bvid_to_series[bvid] = col_name
                except Exception:
                    pass
            elif "x/space/wbi/acc/info" in url or "x/space/acc/info" in url:
                try:
                    data = resp.json()
                    d = data.get("data") or {}
                    if d.get("name"):
                        creator_info["name"] = str(d["name"])
                    if d.get("sign"):
                        creator_info["sign"] = str(d["sign"])
                    if d.get("face"):
                        creator_info["avatar"] = str(d["face"])
                except Exception:
                    pass

        page.on("response", handle_response)

        try:
            # Visit main space homepage first so Bilibili initializes cookies/WBI state and loads collections
            space_home_url = f"https://space.bilibili.com/{mid}"
            page.goto(space_home_url, wait_until="domcontentloaded")
            page.wait_for_timeout(3000)

            # Supplement creator profile from DOM if acc/info wasn't intercepted
            dom_profile = self._extract_dom_profile(page, mid)
            if creator_info["name"] == f"UP_{mid}" and dom_profile.get("name"):
                creator_info["name"] = dom_profile["name"]
            if not creator_info["sign"] and dom_profile.get("sign"):
                creator_info["sign"] = dom_profile["sign"]

            # Navigate into 投稿 tab via click (falls back to direct URL if tab not found)
            tab_clicked = False
            for tab_selector in ("a:has-text('投稿')", ".nav-tab__item:has-text('投稿')"):
                tab = page.locator(tab_selector).first
                try:
                    if tab.is_visible(timeout=1500):
                        tab.click()
                        tab_clicked = True
                        break
                except Exception:
                    continue
            if not tab_clicked:
                page.goto(video_tab_url, wait_until="domcontentloaded")
            page.wait_for_timeout(3500)

            # Paginate across video pages
            for page_idx in range(1, options.max_pages + 1):
                # Fallback to DOM extraction if API response wasn't intercepted on this page
                dom_items = self._extract_dom_videos(page, mid, creator_info["name"])
                if dom_items:
                    existing_bvids = {v.bvid for v in captured_videos}
                    for item in dom_items:
                        if item.bvid not in existing_bvids:
                            captured_videos.append(item)
                            existing_bvids.add(item.bvid)

                if options.limit is not None and len(filter_videos(captured_videos, options)) >= options.limit:
                    break

                if page_idx >= options.max_pages:
                    break

                if not self._click_next_page(page):
                    break

                if options.delay_sec > 0:
                    time.sleep(options.delay_sec)
                page.wait_for_timeout(1500)

            filtered = filter_videos(captured_videos, options)
            # Backfill owner_name, owner_mid, and discovered collection/series names
            for item in filtered:
                if not item.owner_name or item.owner_name == f"UP_{mid}":
                    item.owner_name = creator_info["name"]
                if not item.owner_mid:
                    item.owner_mid = mid
                if not item.series and item.bvid in bvid_to_series:
                    item.series = bvid_to_series[item.bvid]

            profile = CreatorProfile(
                mid=mid,
                name=creator_info["name"],
                space_url=space_home_url,
                sign=creator_info["sign"],
                avatar_url=creator_info["avatar"],
                total_videos=max(creator_info["total"], len(filtered)),
            )
            return profile, filtered
        finally:
            page.close()

    @staticmethod
    def _extract_dom_profile(page: Page, mid: str) -> dict[str, str]:
        try:
            return page.evaluate(
                """() => {
                    const nameEl = document.querySelector('#h-name, .nickname, .upinfo-detail__top .nickname');
                    const signEl = document.querySelector('.h-sign, .pure-text, .upinfo-detail__bottom');
                    const titleName = (document.title || '').replace(/的个人空间.*/, '').trim();
                    return {
                        name: (nameEl?.textContent || titleName || '').trim(),
                        sign: (signEl?.textContent || '').trim()
                    };
                }"""
            )
        except Exception:
            return {"name": f"UP_{mid}", "sign": ""}

    @staticmethod
    def _extract_dom_videos(page: Page, mid: str, owner_name: str) -> list[VideoItem]:
        """Extract visible video cards directly from the rendered DOM as a fallback."""
        try:
            raw_cards = page.evaluate(
                """() => {
                    const links = Array.from(document.querySelectorAll('a[href*="/video/BV"]'));
                    const seen = new Set();
                    const results = [];
                    for (const a of links) {
                        const href = a.getAttribute('href') || '';
                        const match = href.match(/BV[0-9A-Za-z]{10}/);
                        if (!match) continue;
                        const bvid = match[0];
                        if (seen.has(bvid)) continue;
                        const title = (a.getAttribute('title') || a.textContent || '').trim();
                        if (!title) continue;
                        seen.add(bvid);
                        const card = a.closest('li, .bili-video-card, .small-item, .upload-video-card');
                        const durEl = card?.querySelector('.length, .bili-cover-card__stat, .bili-video-card__stats__duration');
                        const dateEl = card?.querySelector('.time, .bili-video-card__subtitle');
                        results.push({
                            bvid,
                            title,
                            duration: (durEl?.textContent || '').trim(),
                            pubdate: (dateEl?.textContent || '').trim()
                        });
                    }
                    return results;
                }"""
            )
        except Exception:
            return []

        items: list[VideoItem] = []
        for card in raw_cards or []:
            bvid = str(card.get("bvid") or "").strip()
            if not bvid:
                continue
            items.append(
                VideoItem(
                    bvid=bvid,
                    title=str(card.get("title") or "").strip(),
                    url=f"https://www.bilibili.com/video/{bvid}/",
                    duration_sec=parse_duration_text(card.get("duration")),
                    pubdate=str(card.get("pubdate") or "").strip(),
                    owner_name=owner_name,
                    owner_mid=mid,
                )
            )
        return items

    @staticmethod
    def _click_next_page(page: Page) -> bool:
        """Attempt to click the 'Next Page' button on Bilibili's space video list."""
        selectors = [
            "button.vui_pagenation--btn-side:has-text('下一页'):not([disabled])",
            "li.be-pager-next:not(.be-pager-disabled)",
            "a:has-text('下一页')",
            "button:has-text('下一页'):not([disabled])",
        ]
        for selector in selectors:
            locator = page.locator(selector).first
            try:
                if locator.is_visible(timeout=800):
                    locator.click()
                    return True
            except Exception:
                continue
        return False
