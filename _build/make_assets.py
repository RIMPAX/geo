#!/usr/bin/env python3
"""Generate RIMPAX brand assets locally (no external image dependencies)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
os.makedirs(OUT, exist_ok=True)

KR = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"
LAT_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
LAT_REG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

NAVY = (11, 59, 140)
NAVY_DEEP = (7, 34, 78)
ORANGE = (242, 107, 29)
WHITE = (255, 255, 255)
LIGHT = (214, 226, 246)


def font(path, size):
    return ImageFont.truetype(path, size)


def draw_arrow(d, x, y, size, color=WHITE, width=None):
    """Up-right arrow mark matching the RIMPAX wordmark glyph."""
    w = width or max(3, int(size * 0.13))
    # shaft
    d.line([(x + size * 0.06, y + size * 0.94), (x + size * 0.70, y + size * 0.30)], fill=color, width=w)
    # head (top and right edges of the arrow) — square caps keep the corner crisp
    d.line([(x + size * 0.26, y + size * 0.06), (x + size * 0.94, y + size * 0.06)], fill=color, width=w)
    d.line([(x + size * 0.94, y + size * 0.06), (x + size * 0.94, y + size * 0.74)], fill=color, width=w)


def rounded(draw, box, r, fill):
    draw.rounded_rectangle(box, radius=r, fill=fill)


# ---------------------------------------------------------------- logo 512
S = 512
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
rounded(d, (0, 0, S - 1, S - 1), 96, NAVY + (255,))
# soft top-left glow
glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse((-140, -180, 400, 360), fill=(40, 108, 214, 150))
glow = glow.filter(ImageFilter.GaussianBlur(90))
base = Image.new("RGBA", (S, S), (0, 0, 0, 0))
bd = ImageDraw.Draw(base)
rounded(bd, (0, 0, S - 1, S - 1), 96, NAVY + (255,))
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle((0, 0, S - 1, S - 1), radius=96, fill=255)
base.paste(glow, (0, 0), Image.composite(glow, Image.new("RGBA", (S, S), (0, 0, 0, 0)), mask))
img = base
d = ImageDraw.Draw(img)
draw_arrow(d, 138, 118, 190, WHITE, width=26)
f_word = font(LAT_BOLD, 96)
f_sub = font(LAT_REG, 30)
word = "RIMPAX"
tw = d.textlength(word, font=f_word)
d.text(((S - tw) / 2, 340), word, font=f_word, fill=WHITE)
sub = "CONSULTING"
sw = d.textlength(sub, font=f_sub)
d.text(((S - sw) / 2, 440), sub, font=f_sub, fill=ORANGE)
img.save(os.path.join(OUT, "logo.png"))

# ---------------------------------------------------------------- og image
W, H = 1200, 630
og = Image.new("RGB", (W, H), NAVY_DEEP)
od = ImageDraw.Draw(og)
# vertical gradient
for y in range(H):
    t = y / H
    r = int(NAVY_DEEP[0] + (NAVY[0] + 22 - NAVY_DEEP[0]) * t)
    g = int(NAVY_DEEP[1] + (NAVY[1] + 26 - NAVY_DEEP[1]) * t)
    b = int(NAVY_DEEP[2] + (NAVY[2] + 30 - NAVY_DEEP[2]) * t)
    od.line([(0, y), (W, y)], fill=(r, g, b))
# blueprint grid (faint)
grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(grid)
for x in range(0, W, 80):
    gd.line([(x, 0), (x, H)], fill=(255, 255, 255, 9), width=1)
for y in range(0, H, 80):
    gd.line([(0, y), (W, y)], fill=(255, 255, 255, 9), width=1)
# soft orange glow bottom-right
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd2 = ImageDraw.Draw(glow)
gd2.ellipse((780, 320, 1400, 900), fill=(242, 107, 29, 44))
glow = glow.filter(ImageFilter.GaussianBlur(140))
base = og.convert("RGBA")
base = Image.alpha_composite(base, grid)
base = Image.alpha_composite(base, glow)
og = base.convert("RGB")
od = ImageDraw.Draw(og)

# logo row
draw_arrow(od, 84, 74, 40, WHITE, width=6)
f_logo = font(LAT_BOLD, 40)
od.text((140, 76), "RIMPAX", font=f_logo, fill=WHITE)
f_logo_sub = font(LAT_REG, 20)
od.text((352, 94), "CONSULTING", font=f_logo_sub, fill=ORANGE)

# label
f_lab = font(LAT_BOLD, 22)
od.text((86, 196), "REAL IMPACT  XOLUTIONS  CONSULTING GROUP", font=f_lab, fill=(150, 180, 226))

# korean headline
f_h = font(KR, 74)
od.text((80, 248), "림팩스컨설팅", font=f_h, fill=WHITE, stroke_width=1, stroke_fill=WHITE)
f_h2 = font(KR, 40)
od.text((84, 356), "중소기업 정책자금 · 정부지원사업 · 경영컨설팅", font=f_h2, fill=(226, 236, 250))

# orange rule
od.rectangle((86, 428, 190, 434), fill=ORANGE)

f_tag = font(KR, 30)
od.text((84, 462), "정직과 실행의 이름, 실행형 성장 파트너", font=f_tag, fill=(196, 214, 240))

# bottom url
f_url = font(LAT_BOLD, 26)
od.text((W - 84 - od.textlength("rimpax.com", font=f_url), 540), "rimpax.com", font=f_url, fill=WHITE)
og.save(os.path.join(OUT, "og-image.png"), optimize=True)

# ---------------------------------------------------------------- favicons
for size, name in ((32, "favicon-32.png"), (180, "apple-touch-icon.png")):
    ic = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    idr = ImageDraw.Draw(ic)
    rounded(idr, (0, 0, size - 1, size - 1), max(4, size // 5), NAVY + (255,))
    pad = size * 0.22
    draw_arrow(idr, pad, pad, size - 2 * pad, WHITE, width=max(2, int(size * 0.10)))
    ic.save(os.path.join(OUT, name))

print("assets written:", sorted(os.listdir(OUT)))
