#!/usr/bin/env python3
"""Deterministic one-page world-news image for Saturday 5 December 2026.

Draws a newspaper front page (2048px supersampled canvas, LANCZOS downscale
to 1024x1024) with six story cards, each a simple vector icon plus short
labels, and an 'also today' footer strip. No randomness, no network.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W = 2048
OUT = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")

INK = "#12203a"
PAPER = "#f7f3e8"
RED = "#c0392b"
CARD = "#ffffff"

def font(size, bold=True):
    for name in (("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"),):
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            pass
    try:
        return ImageFont.load_default(size)
    except Exception:
        return ImageFont.load_default()

F_HEAD = font(84)
F_SUB = font(52)
F_CARD = font(56)
F_TAG = font(34)
F_BODY = font(34)
F_FOOT = font(44)

def rrect(d, box, r, **kw):
    d.rounded_rectangle(box, radius=r, **kw)

def icon_ballot(d, cx, cy, s):
    # ballot box with a paper sliding in, Gambian flag stripes behind
    for i, col in enumerate(("#3a7728", "#ce1126", "#0c5cba")):
        d.rectangle([cx - s, cy - s + i * s // 2, cx + s, cy - s + i * s // 2 + s // 3], fill=col)
    rrect(d, [cx - s // 2, cy, cx + s // 2, cy + s // 2], 14, fill="#5b4632")
    d.polygon([(cx - s // 4, cy), (cx + s // 4, cy), (cx + s // 8, cy - s // 3),
               (cx - s // 8 - s // 6, cy - s // 5)], fill="#f7f3e8", outline=INK)

def icon_flames(d, cx, cy, s):
    # burning building: facade, windows, flames above
    d.rectangle([cx - s, cy - s // 3, cx + s, cy + s // 2], fill="#8a8f98")
    for wx in (-1, 0, 1):
        d.rectangle([cx + wx * s // 2 - s // 6, cy - s // 8,
                     cx + wx * s // 2 + s // 6, cy + s // 8], fill="#3a4150")
    d.polygon([(cx - s // 2, cy - s // 3), (cx, cy - s), (cx + s // 2, cy - s // 3)], fill="#e8622a")
    d.polygon([(cx - s // 4, cy - s // 3), (cx - s // 8, cy - s // 1.7), (cx + s // 8, cy - s // 3)], fill="#f2b23a")

def icon_missile(d, cx, cy, s):
    # rising missile with trail over a dome skyline
    d.ellipse([cx - s, cy + s // 2 - s // 4, cx - s // 2, cy + s // 2 + s // 4], fill="#9aa3ad")
    d.rectangle([cx, cy + s // 2 - s // 4, cx + s, cy + s // 2 + s // 4], fill="#9aa3ad")
    for k in (-40, 0, 40):
        d.ellipse([cx + k - s // 10, cy + s // 2 + s // 16 - s // 10,
                   cx + k + s // 10, cy + s // 2 + s // 16 + s // 10], fill="#5b636e")
    d.polygon([(cx - s // 6, cy + s // 4), (cx + s // 6, cy + s // 4),
               (cx + s // 6, cy - s // 2), (cx, cy - s * 3 // 4), (cx - s // 6, cy - s // 2)], fill="#c9ced6")
    for i in range(3):
        d.ellipse([cx - 8 + i * 14, cy - s * 3 // 4 - 90 + i * 60, cx + 8 + i * 14,
                   cy - s * 3 // 4 - 60 + i * 60], fill="#e0e4ea")

def icon_tanker(d, cx, cy, s):
    # oil tanker on waves, naval mine beside it
    d.polygon([(cx - s, cy), (cx + s, cy), (cx + s - s // 4, cy + s // 3),
               (cx - s + s // 4, cy + s // 3)], fill="#4a5568")
    d.rectangle([cx - s + s // 3, cy - s // 2, cx + s - s // 3, cy], fill="#cbd3db")
    d.rectangle([cx - s // 6, cy - s * 3 // 4, cx + s // 6, cy - s // 2], fill="#4a5568")
    for wx, wy in ((-s - 10, s // 2), (0, s // 2), (s + 10, s // 2)):
        d.arc([cx + wx - s // 3, cy + wy - s // 6, cx + wx + s // 3, cy + wy + s // 6], 180, 360, fill="#2b6cb0", width=12)
    mx, my = cx + s + s // 2, cy + s // 6
    d.ellipse([mx - s // 4, my - s // 4, mx + s // 4, my + s // 4], fill="#2d3748")
    for k in range(8):
        d.line([mx + k * s // 12 - s // 6, my - s // 3, mx + k * s // 12 - s // 6, my + s // 3], fill="#a0aec0", width=6)

def icon_island(d, cx, cy, s):
    # Papua: big island blob with a grief marker
    d.polygon([(cx - s, cy - s // 4), (cx - s // 3, cy - s // 2), (cx + s // 2, cy - s // 2),
               (cx + s, cy), (cx + s // 3, cy + s // 2), (cx - s // 2, cy + s // 3)], fill="#48a05a")
    d.ellipse([cx - s // 3, cy - s // 8, cx + s // 3, cy + s // 4], fill="#2f7a3c")
    d.rectangle([cx - 12, cy - s, cx + 12, cy - s // 2], fill=INK)
    d.ellipse([cx - s // 5, cy - s, cx + s // 5, cy - s * 3 // 5], fill=RED)

def icon_flood(d, cx, cy, s):
    # flooded camp: waves over a tent, aid crate floating
    d.polygon([(cx - s * 3 // 4, cy + s // 4), (cx, cy - s * 2 // 3), (cx + s * 3 // 4, cy + s // 4)],
              fill="#d69e2e")
    d.rectangle([cx - 10, cy - s * 2 // 3, cx + 10, cy - s * 2 // 5], fill=INK)
    for i, col in enumerate(("#4299e1", "#2b6cb0")):
        y = cy + s // 3 + i * s // 4
        d.arc([cx - s, y - s // 4, cx - s // 3, y + s // 6], 180, 360, fill=col, width=14)
        d.arc([cx - s // 3, y - s // 4, cx + s // 3, y + s // 6], 180, 360, fill=col, width=14)
        d.arc([cx + s // 3, y - s // 4, cx + s, y + s // 6], 180, 360, fill=col, width=14)
    rrect(d, [cx + s // 3, cy - s // 8, cx + s * 4 // 5, cy + s // 4], 10, fill="#dd6b20")

STORIES = [
    ("GAMBIA VOTES", "Presidential election, West Africa", "GAMBIA", icon_ballot, "#f0f4ea"),
    ("KYIV HIT AGAIN", "Russia strikes mall on 3rd day", "UKRAINE", icon_flames, "#f3e9e4"),
    ("MISSILE OVER RIYADH", "Houthi rocket reaches the capital", "SAUDI ARABIA", icon_missile, "#eaf0f3"),
    ("TANKERS HIT MINES", "Iran war spreads to Hormuz", "GULF", icon_tanker, "#e7eef6"),
    ("PAPUA RIOTS: 62 DEAD", "Deadly unrest in Indonesia", "INDONESIA", icon_island, "#eaf3ea"),
    ("GAZA FLOODS", "UN chief urges aid access now", "GAZA", icon_flood, "#e9ecf2"),
]

FOOTER = "ALSO: DOHA FORUM OPENS \u00b7 NVIDIA CHIEF GRILLED IN SENATE"

def draw_card(d, x, y, w, h, title, sub, tag, icon, bg):
    rrect(d, [x, y, x + w, y + h], 28, fill=CARD, outline=INK, width=6)
    d.rectangle([x, y, x + w, y + 16], fill=RED)
    icon(d, x + w // 2, y + 158, 105)
    d.text((x + 34, y + 268), title, font=F_CARD, fill=INK)
    d.text((x + 34, y + 344), sub, font=F_BODY, fill="#4a5568")
    d.text((x + 34, y + h - 48), tag, font=F_TAG, fill=RED)

def main():
    img = Image.new("RGB", (W, W), PAPER)
    d = ImageDraw.Draw(img)
    # masthead
    d.rectangle([0, 0, W, 330], fill=INK)
    d.text((70, 60), "THE WORLD", font=font(150), fill=PAPER)
    d.text((70, 240), "SATURDAY \u00b7 5 DECEMBER 2026 \u00b7 THE DAY'S NEWS ON ONE PAGE",
           font=F_SUB, fill="#f2b23a")
    d.rectangle([0, 330, W, 356], fill=RED)
    # story grid: 2 columns x 3 rows
    gx, gy, gap = 60, 420, 40
    cw = (W - gx * 2 - gap) // 2
    ch = (W - gy - 220 - gap * 2) // 3
    for i, (title, sub, tag, icon, bg) in enumerate(STORIES):
        x = gx + (i % 2) * (cw + gap)
        y = gy + (i // 2) * (ch + gap)
        draw_card(d, x, y, cw, ch, title, sub, tag, icon, bg)
    # footer strip
    fy = W - 170
    d.rectangle([0, fy, W, W], fill=INK)
    f = F_FOOT
    while d.textlength(FOOTER, font=f) > W - 140 and f.size > 24:
        f = font(f.size - 2)
    d.text((70, fy + (120 - f.size) // 2 + 8), FOOTER, font=f, fill="#e2e8f0")
    # 2048 -> 1024, LANCZOS
    out = img.resize((1024, 1024), Image.LANCZOS)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT, "PNG", optimize=True)

if __name__ == "__main__":
    main()
