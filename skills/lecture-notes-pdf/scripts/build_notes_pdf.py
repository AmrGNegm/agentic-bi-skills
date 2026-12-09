#!/usr/bin/env python3
"""Render a notes HTML file to PDF with headless Chromium.

Usage:
    python3 build_notes_pdf.py notes.html out.pdf

Chromium is used rather than weasyprint/wkhtmltopdf because the notes rely on
web fonts, CSS gradients (the highlighter effect) and inline SVG filters (the
hand-drawn wobble) — the older engines drop all three.
"""

import sys
import pathlib
import time

from playwright.sync_api import sync_playwright


def build(html_path: str, pdf_path: str) -> None:
    src = pathlib.Path(html_path).resolve()
    if not src.exists():
        sys.exit(f"error: {src} not found")

    out = pathlib.Path(pdf_path).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(src.as_uri(), wait_until="networkidle")

        # Web fonts must be resolved before layout is measured, otherwise the
        # first render falls back to a system font and line breaks shift.
        page.evaluate("document.fonts.ready")
        time.sleep(1.2)

        page.pdf(
            path=str(out),
            format="A4",
            print_background=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            prefer_css_page_size=True,
        )
        browser.close()

    size_kb = out.stat().st_size / 1024
    print(f"wrote {out} ({size_kb:.0f} KB)")


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    build(sys.argv[1], sys.argv[2])


if __name__ == "__main__":
    main()
