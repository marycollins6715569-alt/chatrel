"""Capture screenshots of the 6 HTML reports for README and docs.

Assumes ``chatrel analyze sample_data/synthetic_couple.json --out ./output``
has already been run (so ``output/*.html`` exist).

Writes PNGs to ``docs/screenshots/``.

Usage:
    pip install playwright
    python -m playwright install chromium
    python scripts/capture_screenshots.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "output"
SCREENSHOTS = ROOT / "docs" / "screenshots"
SCREENSHOTS.mkdir(parents=True, exist_ok=True)

PAGES = [
    ("index.html", "portal.png", 900),
    ("depth_report.html", "depth.png", 1600),
    ("attachment_forecast_report.html", "attachment.png", 1800),
    ("conflict_report.html", "conflict.png", 1400),
    ("resilience_report.html", "resilience.png", 1400),
    ("memory_book.html", "memory.png", 1600),
]


def main() -> None:
    with sync_playwright() as p:
        # Prefer the system browser if Chromium isn't installed separately.
        try:
            browser = p.chromium.launch(channel="msedge")
        except Exception:
            try:
                browser = p.chromium.launch(channel="chrome")
            except Exception:
                browser = p.chromium.launch()
        context = browser.new_context(
            viewport={"width": 1280, "height": 900},
            device_scale_factor=1.5,
        )
        for html_name, png_name, clip_height in PAGES:
            html_path = OUTPUT / html_name
            if not html_path.exists():
                print(f"skip (not found): {html_name}")
                continue
            page = context.new_page()
            page.goto(html_path.as_uri(), wait_until="domcontentloaded", timeout=60_000)
            try:
                page.wait_for_load_state("networkidle", timeout=15_000)
            except Exception:
                pass  # plotly CDN is slow / offline — proceed anyway
            # Give Plotly charts time to render
            page.wait_for_timeout(2500)
            target = SCREENSHOTS / png_name
            page.screenshot(
                path=str(target),
                clip={"x": 0, "y": 0, "width": 1280, "height": clip_height},
            )
            print(f"wrote {target.relative_to(ROOT)}")
            page.close()
        browser.close()


if __name__ == "__main__":
    main()
