#!/usr/bin/env bash
set -euo pipefail

echo "==> Installing Python package in editable mode..."
pip install -e ".[dev]"

echo "==> Checking Playwright Chromium..."
if [ -z "${PLAYWRIGHT_BROWSERS_PATH:-}" ] && [ ! -d "$HOME/.cache/ms-playwright" ]; then
    playwright install chromium
else
    echo "Playwright browser path detected: ${PLAYWRIGHT_BROWSERS_PATH:-$HOME/.cache/ms-playwright}"
fi

echo "==> Verifying CLI and dependencies..."
python3 -c "import playwright, yt_dlp, rich; print('Python dependencies OK')"
bili-archive --help >/dev/null && echo "CLI 'bili-archive' OK"

echo "==> Environment setup complete!"
