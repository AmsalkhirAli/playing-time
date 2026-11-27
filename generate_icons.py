# Regenerates icon-512.png, icon-192.png and apple-touch-icon.png (requires Pillow: pip install pillow)
# Brand icon: turf green, small amber clock, "AliAmsalkhir" / "SW SOLUTIONS".
from PIL import Image, ImageDraw, ImageFont

FONT = '/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf'   # macOS
TURF, STRIPE, CHALK, AMBER = '#0f4d32', '#11573a', '#f4f7f3', '#f2b632'


def fit(d, text, max_w, size):
    """Largest font size (<= size) whose text fits in max_w."""
    while size > 8:
        f = ImageFont.truetype(FONT, size)
        if d.textlength(text, font=f) <= max_w:
            return f
        size -= 2
    return ImageFont.truetype(FONT, size)


def icon(size, path):
    S = size * 4
    im = Image.new('RGB', (S, S), TURF)
    d = ImageDraw.Draw(im)
    w = S // 8
    for i in range(0, 8, 2):                                  # mowing stripes
        d.rectangle([i * w, 0, (i + 1) * w, S], fill=STRIPE)
    c = S / 2

    # amber clock, top
    cy, r = S * 0.30, S * 0.13
    d.ellipse([c - r, cy - r, c + r, cy + r], fill=AMBER)
    hw = int(S * 0.022)
    d.line([(c, cy), (c, cy - r * 0.70)], fill=TURF, width=hw)
    d.line([(c, cy), (c + r * 0.55, cy + r * 0.18)], fill=TURF, width=hw)
    d.ellipse([c - hw, cy - hw, c + hw, cy + hw], fill=TURF)

    # text, kept inside the central 80% so maskable crops don't cut it
    safe = S * 0.74
    name = fit(d, 'AliAmsalkhir', safe, int(S * 0.20))
    d.text((c, S * 0.62), 'AliAmsalkhir', font=name, fill=CHALK, anchor='mm')
    d.line([(c - safe * 0.32, S * 0.715), (c + safe * 0.32, S * 0.715)], fill=CHALK, width=int(S * 0.008))
    tag = fit(d, 'SW SOLUTIONS', safe * 0.66, int(S * 0.10))
    d.text((c, S * 0.79), 'SW SOLUTIONS', font=tag, fill=AMBER, anchor='mm')

    im.resize((size, size), Image.LANCZOS).save(path)


icon(512, 'icon-512.png')
icon(192, 'icon-192.png')
icon(180, 'apple-touch-icon.png')
