# Regenerates icon-512.png, icon-192.png and apple-touch-icon.png (requires Pillow: pip install pillow)
from PIL import Image, ImageDraw

def icon(size, path):
    S = size * 4
    im = Image.new('RGB', (S, S), '#0f4d32')
    d = ImageDraw.Draw(im)
    w = S // 8
    for i in range(0, 8, 2):                      # mowing stripes
        d.rectangle([i * w, 0, (i + 1) * w, S], fill='#11573a')
    c = S / 2; chalk = '#f4f7f3'; lw = int(S * 0.035)
    d.line([(c, S * 0.12), (c, S * 0.88)], fill=chalk, width=lw)   # halfway line
    r = S * 0.26
    d.ellipse([c - r, c - r, c + r, c + r], outline=chalk, width=lw)  # centre circle
    r2 = S * 0.17
    d.ellipse([c - r2, c - r2, c + r2, c + r2], fill='#f2b632')       # amber clock
    hw = int(S * 0.03)
    d.line([(c, c), (c, c - r2 * 0.72)], fill='#0f4d32', width=hw)
    d.line([(c, c), (c + r2 * 0.55, c + r2 * 0.18)], fill='#0f4d32', width=hw)
    d.ellipse([c - hw, c - hw, c + hw, c + hw], fill='#0f4d32')
    im.resize((size, size), Image.LANCZOS).save(path)

icon(512, 'icon-512.png')
icon(192, 'icon-192.png')
icon(180, 'apple-touch-icon.png')
