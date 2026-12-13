"""Playwright headless browser session manager with cookie loading and clean defaults."""

from __future__ import annotations

import json
from dataclasses import dataclass
from http.cookiejar import MozillaCookieJar
from pathlib import Path
from typing import Any

from playwright.sync_api import Browser, BrowserContext, Page, Playwright, sync_playwright

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)


@dataclass
class BrowserConfig:
    """Runtime options for the headless Chromium session."""

    headless: bool = True
    timeout_ms: int = 30_000
    cookies_file: str | Path | None = None
    user_agent: str = DEFAULT_USER_AGENT
    locale: str = "zh-CN"
    viewport_width: int = 1440
    viewport_height: int = 900
    proxy: str | None = None


def load_cookies_for_playwright(cookies_file: str | Path) -> list[dict[str, Any]]:
    """Load cookies from either Playwright JSON format or Netscape cookies.txt format."""
    path = Path(cookies_file)
    if not path.exists():
        raise FileNotFoundError(f"Cookies file not found: {path}")

    raw_text = path.read_text(encoding="utf-8", errors="ignore").strip()
    if not raw_text:
        return []

    # JSON cookies (Playwright / EditThisCookie format)
    if raw_text.startswith("[") or raw_text.startswith("{"):
        parsed = json.loads(raw_text)
        items = parsed.get("cookies", []) if isinstance(parsed, dict) else parsed
        result: list[dict[str, Any]] = []
        for item in items:
            if not isinstance(item, dict) or "name" not in item or "value" not in item:
                continue
            cookie: dict[str, Any] = {
                "name": str(item["name"]),
                "value": str(item["value"]),
                "domain": str(item.get("domain", ".bilibili.com")),
                "path": str(item.get("path", "/")),
            }
            if "expires" in item and item["expires"] is not None:
                cookie["expires"] = float(item["expires"])
            elif "expirationDate" in item and item["expirationDate"] is not None:
                cookie["expires"] = float(item["expirationDate"])
            if "httpOnly" in item:
                cookie["httpOnly"] = bool(item["httpOnly"])
            if "secure" in item:
                cookie["secure"] = bool(item["secure"])
            result.append(cookie)
        return result

    # Netscape cookies.txt format
    jar = MozillaCookieJar()
    jar.load(str(path), ignore_discard=True, ignore_expires=True)
    cookies: list[dict[str, Any]] = []
    for c in jar:
        entry: dict[str, Any] = {
            "name": c.name,
            "value": c.value,
            "domain": c.domain,
            "path": c.path,
            "secure": bool(c.secure),
        }
        if c.expires:
            entry["expires"] = float(c.expires)
        cookies.append(entry)
    return cookies


class HeadlessBrowserSession:
    """Context manager wrapping a Playwright Chromium browser and context."""

    def __init__(self, config: BrowserConfig | None = None) -> None:
        self.config = config or BrowserConfig()
        self._pw: Playwright | None = None
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None

    def __enter__(self) -> HeadlessBrowserSession:
        self.start()
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()

    def start(self) -> None:
        """Start Playwright and create a configured Chromium context."""
        if self._context is not None:
            return
        self._pw = sync_playwright().start()
        launch_kwargs: dict[str, Any] = {
            "headless": self.config.headless,
            "args": [
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
            ],
        }
        if self.config.proxy:
            launch_kwargs["proxy"] = {"server": self.config.proxy}

        self._browser = self._pw.chromium.launch(**launch_kwargs)
        self._context = self._browser.new_context(
            user_agent=self.config.user_agent,
            locale=self.config.locale,
            viewport={
                "width": self.config.viewport_width,
                "height": self.config.viewport_height,
            },
        )
        self._context.set_default_timeout(self.config.timeout_ms)

        # Light anti-detection property for clean browser rendering
        self._context.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined});"
        )

        if self.config.cookies_file:
            cookies = load_cookies_for_playwright(self.config.cookies_file)
            if cookies:
                self._context.add_cookies(cookies)

    def new_page(self) -> Page:
        """Open a new tab in the active browser context."""
        if self._context is None:
            self.start()
        assert self._context is not None
        page = self._context.new_page()
        page.set_default_timeout(self.config.timeout_ms)
        return page

    def close(self) -> None:
        """Gracefully shut down context, browser, and Playwright."""
        if self._context is not None:
            try:
                self._context.close()
            finally:
                self._context = None
        if self._browser is not None:
            try:
                self._browser.close()
            finally:
                self._browser = None
        if self._pw is not None:
            try:
                self._pw.stop()
            finally:
                self._pw = None
