#!/usr/bin/env python3
"""Draw the front page of 5 December 2026 world news as one 1024x1024 image.

Pure stdlib + Pillow. No network, no external image files: every picture on
the page is drawn in code with PIL primitives.
Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 227)      # newsprint cream
INK = (17, 17, 17)           # near black
RED = (192, 39, 43)          # headline red
BLUE = (31, 78, 121)         # deep blue
YELLOW = (242, 194, 0)
ORANGE = (230, 126, 34)
GREY = (120, 120, 115)
LIGHTGREY = (200, 200, 192)

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.18)
    for i, ln in enumerate(lines):
        draw.text((x, y + i * leading), ln, font=fnt, fill=fill)
    return y + len(lines) * leading


# ---------------------------------------------------------------- drawings
def draw_explosion(d, ox, oy, s):
    """Grenade blast: starburst, smoke, broken building (Lebanon lead)."""
    cx, cy = ox + s * 0.55, oy + s * 0.52
    # smoke clouds
    for (sx, sy, r) in [(0.18, 0.22, 0.16), (0.82, 0.18, 0.14), (0.88, 0.62, 0.12)]:
        d.ellipse([ox + s * sx - r * s, oy + s * sy - r * s,
                   ox + s * sx + r * s, oy + s * sy + r * s], fill=GREY)
    # building silhouette, broken roofline
    d.polygon([(ox + s * 0.05, oy + s), (ox + s * 0.05, oy + s * 0.55),
               (ox + s * 0.22, oy + s * 0.42), (ox + s * 0.30, oy + s * 0.55),
               (ox + s * 0.38, oy + s * 0.48), (ox + s * 0.38, oy + s),
               (ox + s * 0.05, oy + s)], fill=(60, 60, 60))
    for wy in (0.62, 0.74, 0.86):
        for wx in (0.10, 0.20, 0.30):
            d.rectangle([ox + s * wx, oy + s * wy, ox + s * (wx + 0.05), oy + s * (wy + 0.07)],
                        fill=YELLOW)
    # starburst
    import math
    pts = []
    for i in range(24):
        ang = math.pi * i / 12
        r = s * (0.34 if i % 2 == 0 else 0.16)
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=ORANGE)
    pts2 = []
    for i in range(16):
        ang = math.pi * i / 8
        r = s * (0.20 if i % 2 == 0 else 0.09)
        pts2.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts2, fill=YELLOW)
    d.ellipse([cx - s * 0.07, cy - s * 0.07, cx + s * 0.07, cy + s * 0.07], fill=RED)


def draw_bitcoin(d, ox, oy, s):
    """Cracked orange coin, falling red arrow and chart (Bitcoin < $50k)."""
    cx, cy, r = ox + s * 0.42, oy + s * 0.46, s * 0.34
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ORANGE, outline=INK, width=4)
    bf = font(BOLD, int(s * 0.52))
    d.text((cx, cy - s * 0.02), "B", font=bf, fill=(255, 255, 255), anchor="mm")
    d.line([(cx - s * 0.10, cy - s * 0.28), (cx - s * 0.10, cy + s * 0.28)], fill=(255, 255, 255), width=5)
    d.line([(cx + s * 0.02, cy - s * 0.28), (cx + s * 0.02, cy + s * 0.28)], fill=(255, 255, 255), width=5)
    # crack
    d.line([(cx + s * 0.18, cy - s * 0.30), (cx + s * 0.05, cy - s * 0.08),
            (cx + s * 0.22, cy + s * 0.10), (cx + s * 0.08, cy + s * 0.32)],
           fill=INK, width=4)
    # falling chart + arrow
    pts = [(ox + s * 0.62, oy + s * 0.12), (ox + s * 0.74, oy + s * 0.30),
           (ox + s * 0.84, oy + s * 0.26), (ox + s * 0.97, oy + s * 0.55)]
    d.line(pts, fill=RED, width=6, joint="curve")
    d.polygon([(ox + s * 0.97, oy + s * 0.55), (ox + s * 0.86, oy + s * 0.48),
               (ox + s * 0.90, oy + s * 0.66)], fill=RED)


def draw_prison(d, ox, oy, s):
    """Silhouette behind grey prison bars, classified folder (Bolton)."""
    # folder
    d.polygon([(ox + s * 0.08, oy + s * 0.78), (ox + s * 0.08, oy + s * 0.86),
               (ox + s * 0.52, oy + s * 0.86), (ox + s * 0.52, oy + s * 0.78),
               (ox + s * 0.30, oy + s * 0.74), (ox + s * 0.20, oy + s * 0.74)],
              fill=(214, 178, 94), outline=INK, width=2)
    d.text((ox + s * 0.13, oy + s * 0.795), "SECRET", font=font(BOLD, int(s * 0.075)), fill=RED)
    # head + shoulders
    d.ellipse([ox + s * 0.30, oy + s * 0.18, ox + s * 0.62, oy + s * 0.50], fill=(70, 70, 70))
    d.pieslice([ox + s * 0.16, oy + s * 0.48, ox + s * 0.76, oy + s * 1.02], 180, 360, fill=(70, 70, 70))
    # bars
    for i in range(5):
        x = ox + s * (0.08 + i * 0.20)
        d.rectangle([x, oy, x + s * 0.06, oy + s], fill=INK)


def draw_flags(d, ox, oy, s):
    """China and North Korea flags on poles, handshake below (Kim-Xi)."""
    # China flag
    d.rectangle([ox + s * 0.06, oy + s * 0.10, ox + s * 0.46, oy + s * 0.38], fill=RED)
    d.polygon([(ox + s * 0.12, oy + s * 0.13), (ox + s * 0.14, oy + s * 0.18),
               (ox + s * 0.19, oy + s * 0.18), (ox + s * 0.15, oy + s * 0.21),
               (ox + s * 0.17, oy + s * 0.26), (ox + s * 0.12, oy + s * 0.23),
               (ox + s * 0.07, oy + s * 0.26), (ox + s * 0.09, oy + s * 0.21),
               (ox + s * 0.05, oy + s * 0.18), (ox + s * 0.10, oy + s * 0.18)], fill=YELLOW)
    d.line([(ox + s * 0.06, oy + s * 0.10), (ox + s * 0.06, oy + s * 0.86)], fill=INK, width=4)
    # North Korea flag
    x0, y0 = ox + s * 0.54, oy + s * 0.10
    d.rectangle([x0, y0, x0 + s * 0.40, y0 + s * 0.28], fill=BLUE)
    d.rectangle([x0, y0 + s * 0.05, x0 + s * 0.40, y0 + s * 0.23], fill=(255, 255, 255))
    d.rectangle([x0, y0 + s * 0.09, x0 + s * 0.40, y0 + s * 0.19], fill=RED)
    d.ellipse([x0 + s * 0.13, y0 + s * 0.06, x0 + s * 0.25, y0 + s * 0.22], fill=(255, 255, 255))
    d.polygon([(x0 + s * 0.19, y0 + s * 0.09), (x0 + s * 0.20, y0 + s * 0.13),
               (x0 + s * 0.24, y0 + s * 0.13), (x0 + s * 0.21, y0 + s * 0.16),
               (x0 + s * 0.22, y0 + s * 0.19), (x0 + s * 0.19, y0 + s * 0.17),
               (x0 + s * 0.16, y0 + s * 0.19), (x0 + s * 0.17, y0 + s * 0.16),
               (x0 + s * 0.14, y0 + s * 0.13), (x0 + s * 0.18, y0 + s * 0.13)], fill=RED)
    d.line([(x0, y0), (x0, oy + s * 0.86)], fill=INK, width=4)
    # handshake: two clasped hands as interlocked arcs
    d.arc([ox + s * 0.28, oy + s * 0.52, ox + s * 0.72, oy + s * 0.82], 0, 360, fill=INK, width=5)
    d.line([(ox + s * 0.30, oy + s * 0.62), (ox + s * 0.70, oy + s * 0.62)], fill=INK, width=4)
    d.line([(ox + s * 0.30, oy + s * 0.70), (ox + s * 0.70, oy + s * 0.70)], fill=INK, width=4)
    d.text((ox + s * 0.50, oy + s * 0.88), "BEIJING", font=font(BOLD, int(s * 0.11)),
           fill=BLUE, anchor="mm")


def draw_gaza(d, ox, oy, s):
    """Tent in floodwater under rain (Gaza camps)."""
    # rain
    for i in range(9):
        x = ox + s * (0.06 + i * 0.10)
        d.line([(x, oy + s * 0.02), (x - s * 0.05, oy + s * 0.22)], fill=BLUE, width=4)
    # cloud
    d.ellipse([ox + s * 0.30, oy + s * 0.04, ox + s * 0.52, oy + s * 0.16], fill=GREY)
    d.ellipse([ox + s * 0.44, oy + s * 0.02, ox + s * 0.66, oy + s * 0.16], fill=GREY)
    # tent
    d.polygon([(ox + s * 0.14, oy + s * 0.72), (ox + s * 0.50, oy + s * 0.30),
               (ox + s * 0.86, oy + s * 0.72)], fill=(214, 178, 94), outline=INK, width=3)
    d.polygon([(ox + s * 0.42, oy + s * 0.72), (ox + s * 0.50, oy + s * 0.52),
               (ox + s * 0.58, oy + s * 0.72)], fill=INK)
    d.line([(ox + s * 0.14, oy + s * 0.72), (ox + s * 0.86, oy + s * 0.72)], fill=INK, width=3)
    # flood water
    for k, yy in enumerate((0.78, 0.86, 0.94)):
        d.arc([ox + s * 0.02, oy + s * yy, ox + s * 0.98, oy + s * (yy + 0.12)],
              180, 360, fill=BLUE, width=5)


def draw_embassy(d, ox, oy, s):
    """Embassy with columns, German flag, drone above (Berlin summons envoy)."""
    # building
    d.rectangle([ox + s * 0.12, oy + s * 0.34, ox + s * 0.88, oy + s * 0.86],
                fill=(232, 222, 190), outline=INK, width=3)
    d.polygon([(ox + s * 0.06, oy + s * 0.34), (ox + s * 0.50, oy + s * 0.16),
               (ox + s * 0.94, oy + s * 0.34)], fill=RED, outline=INK, width=3)
    for i in range(4):
        x = ox + s * (0.20 + i * 0.17)
        d.rectangle([x, oy + s * 0.42, x + s * 0.07, oy + s * 0.86], fill=(255, 255, 255),
                    outline=INK, width=2)
    d.rectangle([ox + s * 0.42, oy + s * 0.64, ox + s * 0.58, oy + s * 0.86], fill=INK)
    # damage crack on the roof
    d.line([(ox + s * 0.60, oy + s * 0.20), (ox + s * 0.66, oy + s * 0.28),
            (ox + s * 0.62, oy + s * 0.34)], fill=INK, width=4)
    # German flag stripes
    for i, col in enumerate((INK, RED, YELLOW)):
        d.rectangle([ox + s * 0.06, oy + s * (0.90 + i * 0.035),
                     ox + s * 0.94, oy + s * (0.90 + (i + 1) * 0.035)], fill=col)
    # drone
    dx, dy = ox + s * 0.78, oy + s * 0.06
    d.ellipse([dx - s * 0.05, dy - s * 0.03, dx + s * 0.05, dy + s * 0.03], fill=INK)
    for sx in (-1, 1):
        d.line([(dx + sx * s * 0.05, dy), (dx + sx * s * 0.13, dy - s * 0.02)], fill=INK, width=3)
        d.ellipse([dx + sx * s * 0.13 - 4, dy - s * 0.05, dx + sx * s * 0.13 + 4, dy + s * 0.01],
                  fill=GREY)


def draw_chess(d, ox, oy, s):
    """Mini chessboard, king and pawn, '9' for Game 9."""
    n, cs = 4, s / 4
    for r in range(n):
        for c in range(n):
            fill = (255, 255, 255) if (r + c) % 2 == 0 else INK
            d.rectangle([ox + c * cs, oy + r * cs, ox + (c + 1) * cs, oy + (r + 1) * cs],
                        fill=fill, outline=INK, width=2)
    # white king on a dark square
    kx, ky = ox + s * 0.62, oy + s * 0.30
    d.ellipse([kx - s * 0.11, ky - s * 0.11, kx + s * 0.11, ky + s * 0.11],
              fill=(255, 255, 255), outline=INK, width=3)
    d.line([(kx, ky - s * 0.18), (kx, ky - s * 0.04)], fill=INK, width=4)
    d.line([(kx - s * 0.07, ky - s * 0.11), (kx + s * 0.07, ky - s * 0.11)], fill=INK, width=4)
    # black pawn
    px, py = ox + s * 0.30, oy + s * 0.68
    d.ellipse([px - s * 0.08, py - s * 0.14, px + s * 0.08, py - s * 0.02], fill=INK)
    d.polygon([(px - s * 0.11, py + s * 0.12), (px + s * 0.11, py + s * 0.12),
               (px + s * 0.05, py - s * 0.02), (px - s * 0.05, py - s * 0.02)], fill=INK)


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # outer frame
    d.rectangle([4, 4, W - 5, H - 5], outline=INK, width=6)
    d.rectangle([14, 14, W - 15, H - 15], outline=INK, width=2)

    # ---- masthead ----
    d.rectangle([22, 22, W - 23, 158], fill=(255, 255, 255), outline=INK, width=3)
    d.text((W // 2, 46), "THE WORLD IN ONE DAY", font=font(BOLD, 62),
           fill=INK, anchor="ma")
    d.line([(60, 112), (W - 60, 112)], fill=RED, width=4)
    d.text((W // 2, 124), "SATURDAY  5  DECEMBER  2026", font=font(BOLD, 32),
           fill=RED, anchor="ma")

    # ---- lead story: Lebanon ----
    ly0, ly1 = 168, 348
    d.rectangle([22, ly0, W - 23, ly1], fill=(255, 255, 255), outline=INK, width=3)
    d.rectangle([22, ly0, W - 23, ly0 + 30], fill=RED)
    d.text((34, ly0 + 15), "LEAD  •  LEBANON", font=font(BOLD, 20), fill=(255, 255, 255),
           anchor="lm")
    draw_explosion(d, 34, ly0 + 38, 132)
    tx = 190
    d.text((tx, ly0 + 44), "GRENADE BLAST WOUNDS", font=font(BOLD, 40), fill=INK)
    d.text((tx, ly0 + 88), "LEBANESE SOLDIERS", font=font(BOLD, 40), fill=INK)
    d.text((tx, ly0 + 138), "Troops hurt in attack as Hezbollah protests sweep Beirut.",
           font=font(REG, 21), fill=(60, 60, 60))

    # ---- grid of six stories ----
    gx0, gy0 = 22, 358
    cw, chh, gap = 491, 188, 10
    stories = [
        ("MARKETS", BLUE, "BITCOIN SLIDES", "BELOW $50,000",
         "Falls on encryption-security fears; US markets slide too.", draw_bitcoin),
        ("USA", INK, "BOLTON JAILED", "SIX MONTHS",
         "Ex-Trump adviser sentenced over classified material.", draw_prison),
        ("CHINA", RED, "KIM ENDS CHINA", "STATE VISIT",
         "North Korean leader heads home after meeting Xi Jinping.", draw_flags),
        ("GAZA", BLUE, "RAINS FLOOD", "GAZA CAMPS",
         "Winter storms swamp displacement camps; crisis deepens.", draw_gaza),
        ("EUROPE", INK, "BERLIN SUMMONS", "RUSSIAN ENVOY",
         "Drone strike damaged Germany's embassy in Kyiv.", draw_embassy),
        ("SPORT", INK, "CHESS: GAME 9", "IS A DRAW",
         "Gukesh and Sindarov draw in 41 moves; Sindarov leads by two.", draw_chess),
    ]
    for i, (kicker, kcol, h1, h2, sub, draw_fn) in enumerate(stories):
        r, c = divmod(i, 2)
        x0 = gx0 + c * (cw + gap)
        y0 = gy0 + r * (chh + gap)
        d.rectangle([x0, y0, x0 + cw, y0 + chh], fill=(255, 255, 255), outline=INK, width=3)
        d.rectangle([x0, y0, x0 + cw, y0 + 30], fill=kcol)
        d.text((x0 + 12, y0 + 15), kicker, font=font(BOLD, 19), fill=(255, 255, 255), anchor="lm")
        draw_fn(d, x0 + 10, y0 + 38, 140)
        tx = x0 + 162
        d.text((tx, y0 + 46), h1, font=font(BOLD, 27), fill=INK)
        d.text((tx, y0 + 78), h2, font=font(BOLD, 27), fill=INK)
        sub_lines = wrap(d, sub, font(REG, 18), cw - 174)
        text_block(d, tx, y0 + 116, sub_lines[:2], font(REG, 18), (60, 60, 60))

    # ---- footer ticker ----
    fy0, fy1 = 946, 1000
    d.rectangle([22, fy0, W - 23, fy1], fill=INK)
    d.text((W // 2, fy0 + 13), "ALSO:  US JOBS FELL 6,000 IN NOVEMBER  •  NVIDIA TUMBLES ON AI FEARS",
           font=font(BOLD, 19), fill=(255, 255, 255), anchor="ma")
    d.text((W // 2, fy0 + 38), "Every story above happened or was first reported on 5 December 2026.",
           font=font(REG, 16), fill=YELLOW, anchor="ma")

    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    img.save(path, "PNG", optimize=True)
    print("wrote", path, img.size, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
