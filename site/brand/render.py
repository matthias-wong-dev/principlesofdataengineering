"""Render the site's Open Graph image and favicons from og.html and favicon.svg.

One-off brand tooling, not part of the site build (it needs Playwright and Pillow):

    python -m pip install playwright pillow && python -m playwright install chromium
    python site/brand/render.py

Writes og.png and the favicon set into the repository's static/ folder.
"""

import asyncio
from io import BytesIO
from pathlib import Path

from PIL import Image
from playwright.async_api import async_playwright

BRAND = Path(__file__).resolve().parent
STATIC = BRAND.parent.parent / "static"
PNG_SIZES = {
    "favicon-16x16.png": 16,
    "favicon-32x32.png": 32,
    "apple-touch-icon.png": 180,
    "android-chrome-192x192.png": 192,
    "android-chrome-512x512.png": 512,
}


async def main() -> None:
    async with async_playwright() as p:
        browser = await p.chromium.launch()

        page = await browser.new_page(viewport={"width": 1200, "height": 630})
        await page.goto((BRAND / "og.html").as_uri(), wait_until="networkidle")
        await page.evaluate("document.fonts.ready")
        await page.screenshot(path=str(STATIC / "og.png"))

        svg = (BRAND / "favicon.svg").read_text(encoding="utf-8")
        (STATIC / "favicon.svg").write_text(svg, encoding="utf-8")
        icon = await browser.new_page(viewport={"width": 512, "height": 512})
        await icon.set_content(f'<html><body style="margin:0">{svg.replace("<svg ", "<svg width=\'512\' height=\'512\' ", 1)}</body></html>')
        big = Image.open(BytesIO(await icon.screenshot())).convert("RGBA")
        await browser.close()

    for name, size in PNG_SIZES.items():
        big.resize((size, size), Image.LANCZOS).save(STATIC / name)
    big.save(STATIC / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    print(f"Wrote og.png and favicons to {STATIC}")


if __name__ == "__main__":
    asyncio.run(main())
