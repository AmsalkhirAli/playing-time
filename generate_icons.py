# Regenerates the app icons from icon.svg (requires: pip install playwright && playwright install chromium)
#   icon-512.png, icon-192.png        full logo
#   icon-maskable-512.png             logo shrunk into the safe zone, for Android's round/squircle masks
#   apple-touch-icon.png (180)        iOS home screen
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

HERE = Path(__file__).parent
SVG = (HERE / 'icon.svg').read_text()
BG = '#13294b'


def page_html(svg, size, scale=1.0):
    inner = svg.replace('<svg ', f'<svg width="{size}" height="{size}" ', 1)
    if scale != 1.0:   # shrink the mark around the centre, keep the full background
        off = 256 * (1 - scale)
        inner = inner.replace('<g id="mark">', f'<g id="mark" transform="translate({off} {off}) scale({scale})">', 1)
    return f'<html><body style="margin:0;background:{BG}">{inner}</body></html>'


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name, size, scale in [('icon-512.png', 512, 1), ('icon-192.png', 192, 1),
                                  ('apple-touch-icon.png', 180, 1), ('icon-maskable-512.png', 512, .78)]:
            pg = await b.new_page(viewport={'width': size, 'height': size})
            await pg.set_content(page_html(SVG, size, scale))
            await pg.screenshot(path=str(HERE / name), clip={'x': 0, 'y': 0, 'width': size, 'height': size})
            await pg.close()
        await b.close()

asyncio.run(main())
