#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Thursday 3 December 2026.

Renders one 1024x1024 newspaper front page summarising the world's news
for 3 December 2026, from news.json (43 verified stories).

Offline, deterministic: no network, no clock, no unseeded randomness.
Output: /output/entry.png (or $MAKEFUN_OUTPUT_DIR / $OUTPUT_DIR).
Python 3.12 / 3.13, Pillow only.
"""
import json
import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H = 1024, 1024

PAPER = (246, 241, 229)
INK = (26, 26, 26)
GREY = (110, 104, 90)
RED = (164, 31, 34)
BLUE = (43, 74, 111)
TAN = (217, 201, 163)
TAN_D = (190, 170, 128)
GREEN = (46, 107, 52)
AMBER = (138, 109, 0)
CARD = (255, 253, 247)
LINE = (180, 172, 150)

STATUS_FILL = {"CONFIRMED": GREEN, "REPORTED": AMBER, "CLAIM": RED}


def _pick(paths):
    for p in paths:
        if os.path.exists(p):
            return p
    return None


_SERIF = _pick([
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf",
])
_SERIF_B = _pick([
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
])
_SERIF_I = _pick([
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
    "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf",
])
_SANS = _pick([
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
])
_SANS_B = _pick([
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
])


def font(size, bold=False, serif=True, italic=False):
    path = None
    if serif:
        path = _SERIF_B if bold else (_SERIF_I if italic else _SERIF)
    else:
        path = _SANS_B if bold else _SANS
    if path:
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns list of lines that fit `width` px."""
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill=INK, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.25)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def trunc(draw, text, fnt, width):
    if draw.textlength(text, font=fnt) <= width:
        return text
    while text and draw.textlength(text + "...", font=fnt) > width:
        text = text[:-1]
    return text + "..."


def badge(draw, x, y, text, fill, fnt):
    w = int(draw.textlength(text, font=fnt)) + 10
    h = fnt.size + 7
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=fill)
    draw.text((x + 5, y + 3), text, font=fnt, fill=(255, 255, 255))
    return w


def num_badge(draw, x, y, num):
    """Dark circle with a white scene number, pinned on the top-left
    corner of a scene illustration (as on the reference front page)."""
    r = 9
    draw.ellipse([x - r, y - r, x + r, y + r], fill=(26, 26, 26),
                 outline=(255, 255, 255), width=1)
    fnt = font(10, bold=True, serif=False)
    txt = str(num)
    tw = draw.textlength(txt, font=fnt)
    draw.text((x - tw / 2, y - 7), txt, font=fnt, fill=(255, 255, 255))


def hline(draw, x0, x1, y, fill=INK, width=1):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- scenes
# Every scene is a small flat illustration drawn with primitives only.
# Each takes (draw, x, y, w, h) and paints inside that box.

def sc_skyline(d, x, y, w, h):
    # Omaha at dusk: banded sky, low sun, clouds, birds, far hills,
    # then a varied tower row with lit windows and a street below.
    # Drawn on a native 488x92 grid and scaled to fit any box, so the
    # same composition works for the wide v3-v7 lead and the narrower
    # v8 lead column.
    s = w / 488.0
    t = h / 92.0

    def X(v):
        return x + v * s

    def Y(v):
        return y + v * t

    for i, col in enumerate([(238, 214, 170), (232, 196, 140), (224, 178, 120)]):
        d.rectangle([x, y + i * h // 3, x + w, y + (i + 1) * h // 3], fill=col)
    d.ellipse([X(396), Y(6), X(440), Y(50)], fill=(240, 200, 110))
    d.ellipse([X(402), Y(12), X(434), Y(44)], fill=(248, 220, 140))
    for cx, cy, cw in [(36, 14, 46), (150, 8, 60), (296, 18, 52)]:
        d.ellipse([X(cx), Y(cy), X(cx + cw), Y(cy + 12)],
                  fill=(250, 244, 230))
        d.ellipse([X(cx + 10), Y(cy - 5), X(cx + cw - 12), Y(cy + 8)],
                  fill=(250, 244, 230))
    for bx, by in [(120, 22), (140, 16), (250, 12), (268, 20), (330, 26)]:
        d.line([(X(bx), Y(by)), (X(bx + 5), Y(by - 4)),
                (X(bx + 10), Y(by))], fill=(90, 80, 70), width=2)
    base = y + h
    d.polygon([(x, base - 34 * t), (X(70), base - 62 * t),
               (X(150), base - 40 * t), (X(230), base - 66 * t),
               (X(320), base - 42 * t), (X(400), base - 60 * t),
               (x + w, base - 38 * t), (x + w, base),
               (x, base)], fill=(120, 130, 105))
    for bx, bw, bh, col in [
            (0, 44, 66, (74, 80, 96)), (48, 36, 88, (60, 66, 84)),
            (88, 52, 58, (86, 92, 108)), (144, 40, 76, (66, 72, 88)),
            (188, 34, 84, (56, 62, 80)), (226, 46, 62, (82, 88, 104)),
            (276, 38, 84, (64, 70, 86)), (318, 50, 56, (88, 94, 110)),
            (372, 36, 72, (68, 74, 90)), (412, 42, 60, (84, 90, 106)),
            (458, 30, 44, (70, 76, 92))]:
        d.rectangle([X(bx), base - bh * t, X(bx + bw), base], fill=col)
        wy = base - bh * t + 8 * t
        while wy < base - 6 * t:
            wx = X(bx) + 5 * s
            while wx < X(bx + bw) - 4 * s:
                d.rectangle([wx, wy, wx + 4 * s, wy + 5 * t],
                            fill=(240, 210, 110))
                wx += 10 * s
            wy += 11 * t
    d.polygon([(X(202), base - 84 * t), (X(208), base - 84 * t),
               (X(205), base - 92 * t)], fill=(60, 66, 84))
    d.rectangle([x, base - 8 * t, x + w, base], fill=(52, 54, 66))
    cx = x + 20 * s
    while cx < x + w - 20 * s:
        d.rectangle([cx, base - 6 * t, cx + 18 * s, base - 3 * t],
                    fill=(240, 210, 110))
        cx += 60 * s


def sc_gate(d, x, y, w, h):
    # Tiananmen-style gate: blue sky, sun, clouds, red flag poles,
    # double golden roofs with upturned eaves, red wall, columns,
    # three arched doorways and a white marble terrace.
    # Vertical offsets are scaled by t = h/90 (the native height),
    # so the same gate fits the tall v3-v7 side card and the short
    # v8 grid card.
    t = h / 90.0

    def Y(v):
        return y + v * t

    d.rectangle([x, y, x + w, y + h], fill=(206, 226, 236))
    d.ellipse([x + w - 30, Y(6), x + w - 10, Y(26)], fill=(248, 220, 140))
    d.ellipse([x + 8, Y(12), x + 44, Y(22)], fill=(255, 255, 255))
    d.ellipse([x + 20, Y(7), x + 56, Y(17)], fill=(255, 255, 255))
    for px in (x + 9, x + w - 9):
        d.line([(px, Y(24)), (px, y + h - 12)], fill=(90, 60, 40), width=2)
    d.polygon([(x + 9, Y(24)), (x + 23, Y(28)), (x + 9, Y(32))], fill=RED)
    d.polygon([(x + w - 9, Y(24)), (x + w - 23, Y(28)), (x + w - 9, Y(32))],
              fill=RED)
    gx0, gx1 = x + 20, x + w - 20
    cx = x + w // 2
    # upper roof tier
    d.polygon([(cx - 26, Y(24)), (cx, Y(10)), (cx + 26, Y(24)),
               (cx + 20, Y(28)), (cx, Y(17)), (cx - 20, Y(28))],
              fill=(214, 164, 65))
    d.polygon([(cx - 26, Y(24)), (cx - 30, Y(17)), (cx - 20, Y(24))],
              fill=(214, 164, 65))
    d.polygon([(cx + 26, Y(24)), (cx + 30, Y(17)), (cx + 20, Y(24))],
              fill=(214, 164, 65))
    # lower roof tier, wide with upturned corners
    d.polygon([(gx0 - 8, Y(38)), (cx, Y(22)), (gx1 + 8, Y(38)),
               (gx1 + 2, Y(42)), (cx, Y(29)), (gx0 + 2, Y(42))],
              fill=(214, 164, 65))
    d.polygon([(gx0 - 8, Y(38)), (gx0 - 12, Y(28)), (gx0, Y(38))],
              fill=(214, 164, 65))
    d.polygon([(gx1 + 8, Y(38)), (gx1 + 12, Y(28)), (gx1, Y(38))],
              fill=(214, 164, 65))
    for tx in range(gx0, gx1, 10):
        d.line([(tx, Y(33)), (tx + 4, Y(30))], fill=(180, 130, 50), width=1)
    # red wall with columns
    d.rectangle([gx0, Y(42), gx1, y + h - 10], fill=(164, 31, 34))
    for colx in (gx0 + 8, cx - 22, cx + 18, gx1 - 12):
        d.rectangle([colx, Y(44), colx + 4, y + h - 10], fill=(240, 226, 214))
    # three arched doorways
    for ax, aw in ((cx, 22), (cx - 34, 14), (cx + 34, 14)):
        d.rectangle([ax - aw // 2, Y(56), ax + aw // 2, y + h - 10],
                    fill=(60, 30, 30))
        d.pieslice([ax - aw // 2, Y(46), ax + aw // 2, Y(62)], start=180,
                   end=360, fill=(60, 30, 30))
    d.rectangle([cx - 9, Y(44), cx + 9, Y(51)], fill=(250, 246, 235))
    # white marble terrace + plaza
    d.rectangle([gx0 - 4, y + h - 10, gx1 + 4, y + h - 4], fill=(232, 228, 218))
    for tx in range(gx0, gx1, 9):
        d.rectangle([tx, y + h - 10, tx + 3, y + h - 6], fill=(200, 196, 184))
    d.rectangle([x, y + h - 4, x + w, y + h], fill=(190, 184, 168))


def sc_blast(d, x, y, w, h):
    # Kyiv at dusk: purple-grey sky, drifting smoke, dark city silhouette
    # with one broken tower, and a big fireball over the rooftops.
    for i, col in enumerate([(196, 178, 168), (176, 152, 148), (150, 128, 132)]):
        d.rectangle([x, y + i * h // 3, x + w, y + (i + 1) * h // 3], fill=col)
    for sx, sy, sw in [(14, 10, 40), (70, 6, 52), (16, 26, 30)]:
        d.ellipse([x + sx, y + sy, x + sx + sw, y + sy + 12], fill=(120, 108, 112))
        d.ellipse([x + sx + 8, y + sy - 4, x + sx + sw - 8, y + sy + 8],
                  fill=(120, 108, 112))
    cx, cy = x + w // 2 + 8, y + h // 2 - 2
    d.ellipse([cx - 46, cy - 34, cx + 46, cy + 34], fill=(240, 150, 60))
    for r, col in [(38, (220, 120, 40)), (28, (240, 170, 60)), (18, (250, 215, 90))]:
        pts = []
        for i in range(16):
            ang = 3.14159 * i / 8
            rr = r if i % 2 == 0 else r * 0.55
            pts.append((cx + rr * math.cos(ang),
                        cy + rr * math.sin(ang)))
        d.polygon(pts, fill=col)
    for dx, dy in [(-32, -18), (28, -24), (38, 4), (-38, 8), (16, -30)]:
        d.ellipse([cx + dx, cy + dy, cx + dx + 5, cy + dy + 5],
                  fill=(240, 170, 60))
    base = y + h
    for bx, bw, bh in [(0, 26, 34), (28, 20, 48), (50, 30, 28), (84, 24, 40),
                       (110, 22, 30)]:
        d.rectangle([x + bx, base - bh, x + bx + bw, base], fill=(52, 50, 58))
        for wy in range(base - bh + 6, base - 4, 10):
            for wx in range(x + bx + 4, x + bx + bw - 3, 8):
                d.rectangle([wx, wy, wx + 3, wy + 4], fill=(220, 180, 90))
    d.polygon([(x + 28, base - 48), (x + 38, base - 62), (x + 48, base - 48)],
              fill=(52, 50, 58))
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(40, 38, 44))
    for i in range(4):
        d.line([(x + 14 + i * 10, y + h - 24), (x + 20 + i * 10, y + h - 12)],
               fill=(70, 70, 76), width=2)


def sc_satellite(d, x, y, w, h):
    # Low Earth orbit: starry navy sky, the curve of Earth below with
    # land and cloud swirls, a satellite with gridded panels firing a
    # thin beam at a small target satellite.
    d.rectangle([x, y, x + w, y + h], fill=(24, 32, 54))
    for sx, sy, r in [(14, 12, 2), (52, 26, 1), (120, 10, 2), (168, 30, 1),
                      (190, 14, 2), (90, 12, 1), (30, 34, 1), (150, 8, 1),
                      (100, 30, 2), (170, 40, 1), (10, 44, 1), (140, 38, 1)]:
        d.ellipse([x + sx, y + sy, x + sx + r, y + sy + r],
                  fill=(255, 255, 255))
    # Earth limb: a shallow arc band along the bottom of the box,
    # computed from a circle so it stays inside the scene.
    ecx = x + w // 2
    R = 244.0
    cy0 = y + h - 6 + (R - 18.0)
    arc_pts = []
    for px in range(x, x + w + 1, 8):
        arc_pts.append((px, cy0 - math.sqrt(R * R - (px - ecx) ** 2)))
    d.polygon(arc_pts + [(x + w, y + h), (x, y + h)], fill=(43, 74, 111))
    d.line(arc_pts, fill=(90, 140, 190), width=2)
    d.polygon([(x + 20, y + h - 4), (x + 60, y + h - 14), (x + 95, y + h - 6),
               (x + 60, y + h)], fill=(70, 130, 90))
    d.polygon([(x + 130, y + h - 6), (x + 160, y + h - 16), (x + w - 8, y + h - 4),
               (x + 150, y + h)], fill=(70, 130, 90))
    for cx, cy, cw in [(30, h - 14, 30), (110, h - 20, 40), (160, h - 10, 26)]:
        d.ellipse([x + cx, y + cy, x + cx + cw, y + cy + 6],
                  fill=(235, 240, 245))
    cx, cy = x + w // 2 - 10, y + h // 2 - 6
    d.rectangle([cx - 52, cy - 8, cx - 16, cy + 8], fill=(70, 110, 170))
    d.rectangle([cx + 16, cy - 8, cx + 52, cy + 8], fill=(70, 110, 170))
    for gx in range(cx - 50, cx + 52, 9):
        d.line([(gx, cy - 8), (gx, cy + 8)], fill=(110, 150, 200), width=1)
    d.rectangle([cx - 16, cy - 12, cx + 16, cy + 12], fill=(200, 200, 210))
    d.rectangle([cx - 6, cy - 18, cx + 6, cy - 12], fill=(200, 200, 210))
    d.line([(cx + 8, cy - 16), (cx + 30, cy - 22)], fill=(240, 200, 90), width=2)
    d.ellipse([cx + 26, cy - 26, cx + 34, cy - 18], fill=(240, 200, 90))
    tx, ty = x + w - 30, y + 12
    d.line([(cx + 16, cy), (tx, ty)], fill=(240, 90, 70), width=2)
    d.rectangle([tx - 6, ty - 3, tx + 6, ty + 3], fill=(200, 200, 210))
    d.rectangle([tx - 12, ty - 2, tx - 6, ty + 2], fill=(70, 110, 170))
    d.rectangle([tx + 6, ty - 2, tx + 12, ty + 2], fill=(70, 110, 170))
    d.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=(240, 90, 70))


def sc_boat(d, x, y, w, h):
    # Open sea at sunset: layered waves, low sun, a crowded wooden boat
    # with mast and sail, people silhouetted on deck, a floating lifebuoy.
    for i, col in enumerate([(214, 230, 238), (198, 222, 232), (178, 210, 224)]):
        d.rectangle([x, y + i * h // 3, x + w, y + (i + 1) * h // 3], fill=col)
    d.ellipse([x + w - 44, y + 6, x + w - 16, y + 34], fill=(240, 200, 110))
    d.ellipse([x + 10, y + 8, x + 46, y + 18], fill=(255, 255, 255))
    d.ellipse([x + 22, y + 4, x + 58, y + 14], fill=(255, 255, 255))
    for wy in (y + h - 16, y + h - 8):
        for k in range(4):
            d.arc([x + k * 52 - 6, wy - 4, x + k * 52 + 26, wy + 8],
                  start=180, end=360, fill=(43, 74, 111), width=2)
    cx = x + w // 2
    d.polygon([(cx - 58, y + h - 30), (cx + 58, y + h - 30),
               (cx + 38, y + h - 10), (cx - 38, y + h - 10)],
              fill=(120, 70, 40))
    d.polygon([(cx - 58, y + h - 30), (cx + 58, y + h - 30),
               (cx + 52, y + h - 24), (cx - 52, y + h - 24)],
              fill=(90, 52, 30))
    d.line([(cx, y + h - 30), (cx, y + 10)], fill=(80, 50, 30), width=3)
    d.polygon([(cx + 2, y + 12), (cx + 2, y + h - 32),
               (cx + 42, y + h - 32)], fill=(240, 240, 235))
    d.line([(cx + 2, y + 12), (cx + 42, y + h - 32)], fill=(200, 200, 190),
           width=1)
    for px, py in [(-48, -34), (-36, -36), (-24, -34), (-12, -36), (0, -34),
                   (12, -36), (24, -34), (36, -36), (48, -34)]:
        d.ellipse([cx + px - 3, y + h + py, cx + px + 3, y + h + py + 6],
                  fill=(40, 32, 28))
        d.rectangle([cx + px - 4, y + h + py + 6, cx + px + 4, y + h + py + 10],
                    fill=(40, 32, 28))
    d.ellipse([x + 14, y + h - 24, x + 38, y + h - 2], outline=(164, 31, 34),
              width=4)
    d.ellipse([x + 20, y + h - 18, x + 32, y + h - 8], outline=(164, 31, 34),
              width=2)


def sc_clapper(d, x, y, w, h):
    # A cinema tribute: deep red curtain folds, two spotlight beams,
    # a clapperboard with a gold star, a film reel and a small golden
    # statuette on the boards below.
    d.rectangle([x, y, x + w, y + h], fill=(120, 24, 28))
    for fx in range(x, x + w, 22):
        d.polygon([(fx, y), (fx + 11, y), (fx + 6, y + h), (fx - 5, y + h)],
                  fill=(96, 18, 22))
    d.polygon([(x + 8, y), (x + 40, y), (x + 96, y + h), (x + 62, y + h)],
              fill=(250, 240, 200))
    d.polygon([(x + w - 40, y), (x + w - 8, y), (x + w - 62, y + h),
               (x + w - 96, y + h)], fill=(250, 240, 200))
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(60, 40, 30))
    # film reel, left
    rx, ry = x + 26, y + 30
    d.ellipse([rx - 13, ry - 13, rx + 13, ry + 13], fill=(200, 200, 205),
              outline=(90, 90, 96), width=2)
    d.ellipse([rx - 3, ry - 3, rx + 3, ry + 3], fill=(90, 90, 96))
    for ang in (0, 72, 144, 216, 288):
        px = rx + 8 * math.cos(ang * 3.14159 / 180)
        py = ry + 8 * math.sin(ang * 3.14159 / 180)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(90, 90, 96))
    # clapperboard, centre-right
    bx0, by0 = x + 52, y + 14
    d.polygon([(bx0, by0 + 4), (bx0 + w - 70, by0), (bx0 + w - 70, by0 + 10),
               (bx0, by0 + 14)], fill=(30, 30, 30))
    for i in range(4):
        d.polygon([(bx0 + 4 + i * 26, by0 + 4 - i), (bx0 + 24 + i * 26, by0 + 3 - i),
                   (bx0 + 20 + i * 26, by0 + 11 - i), (bx0 + i * 26, by0 + 12 - i)],
                  fill=(255, 255, 255))
    d.rectangle([bx0, by0 + 14, bx0 + w - 70, y + h - 14], fill=(30, 30, 30))
    d.rectangle([bx0 + 6, by0 + 20, bx0 + w - 76, y + h - 20],
                fill=(246, 241, 229))
    cx, cy = bx0 + (w - 70) // 2, by0 + (h - 14) // 2 + 12
    for r, col in [(11, (214, 164, 65)), (6, (240, 200, 110))]:
        pts = []
        for i in range(10):
            ang = 3.14159 * i / 5 - 1.5708
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        d.polygon(pts, fill=col)
    # golden statuette, right
    sx = x + w - 16
    d.rectangle([sx - 7, y + h - 20, sx + 7, y + h - 10], fill=(90, 70, 40))
    d.ellipse([sx - 4, y + h - 44, sx + 4, y + h - 36], fill=(214, 164, 65))
    d.polygon([(sx - 3, y + h - 38), (sx + 3, y + h - 38), (sx + 1, y + h - 22),
               (sx - 1, y + h - 22)], fill=(214, 164, 65))
    d.rectangle([sx - 6, y + h - 26, sx + 6, y + h - 20], fill=(214, 164, 65))


def sc_clinic(d, x, y, w, h):
    # A clinic under a pale sky: white hospital block with a red-cross
    # sign, blue windows, an ambulance, two trees and a small rubble
    # pile at the corner.
    d.rectangle([x, y, x + w, y + h], fill=(224, 232, 236))
    d.ellipse([x + w - 32, y + 6, x + w - 12, y + 26], fill=(240, 200, 110))
    d.ellipse([x + 10, y + 10, x + 44, y + 20], fill=(255, 255, 255))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(150, 170, 130))
    bx0, bx1 = x + 34, x + w - 34
    d.rectangle([bx0, y + 10, bx1, y + h - 12], fill=(250, 250, 246))
    d.rectangle([bx0, y + 10, bx1, y + 16], fill=(120, 120, 120))
    d.rectangle([bx0 + 6, y + 4, bx1 - 6, y + 10], fill=(250, 250, 246),
                outline=(120, 120, 120))
    cx, cy = x + w // 2, y + 24
    d.rectangle([cx - 8, cy - 5, cx + 8, cy + 5], fill=(255, 255, 255))
    d.rectangle([cx - 2, cy - 8, cx + 2, cy + 8], fill=RED)
    d.rectangle([cx - 7, cy - 3, cx + 7, cy + 3], fill=RED)
    for wx in (bx0 + 10, bx0 + 34, bx0 + 58, bx0 + 82):
        d.rectangle([wx, y + 26, wx + 14, y + 40], fill=(140, 180, 205),
                    outline=(90, 110, 130))
    d.rectangle([cx - 12, y + h - 26, cx + 12, y + h - 12], fill=(90, 110, 130))
    d.rectangle([cx - 12, y + h - 26, cx + 12, y + h - 22], fill=(70, 90, 110))
    # ambulance, lower left
    ax, ay = x + 8, y + h - 26
    d.rectangle([ax, ay, ax + 30, ay + 12], fill=(255, 255, 255),
                outline=(120, 120, 120))
    d.rectangle([ax + 20, ay, ax + 30, ay + 12], fill=(220, 60, 60))
    d.rectangle([ax + 8, ay + 3, ax + 14, ay + 9], fill=RED)
    d.ellipse([ax + 4, ay + 10, ax + 10, ay + 16], fill=(30, 30, 30))
    d.ellipse([ax + 20, ay + 10, ax + 26, ay + 16], fill=(30, 30, 30))
    # trees and rubble
    for tx in (x + w - 22, x + w - 40):
        d.rectangle([tx, y + h - 26, tx + 3, y + h - 12], fill=(110, 80, 50))
        d.ellipse([tx - 7, y + h - 38, tx + 10, y + h - 24], fill=(90, 140, 80))
    d.polygon([(x + 52, y + h - 12), (x + 66, y + h - 24), (x + 84, y + h - 12)],
              fill=(160, 155, 145))
    d.line([(x + 60, y + h - 18), (x + 70, y + h - 14)], fill=(110, 105, 95),
           width=1)


def sc_seismo(d, x, y, w, h):
    # Quake: pale sky, jagged mountains, two tilted towers, cracked
    # ground, a seismograph paper strip with a wild red trace, and a
    # blue tsunami wave rolling in at the bottom.
    d.rectangle([x, y, x + w, y + h], fill=(222, 232, 236))
    d.polygon([(x, y + 16), (x + 40, y + 4), (x + 80, y + 14),
               (x + 120, y + 6), (x + 160, y + 16), (x + w, y + 10),
               (x + w, y + 20), (x, y + 20)], fill=(140, 150, 140))
    d.ellipse([x + w - 34, y + 2, x + w - 14, y + 18], fill=(240, 200, 110))
    # tilted towers
    d.polygon([(x + 12, y + 26), (x + 30, y + 22), (x + 34, y + h - 14),
               (x + 16, y + h - 14)], fill=(90, 90, 100))
    d.polygon([(x + w - 40, y + h - 14), (x + w - 22, y + h - 14),
               (x + w - 26, y + 24), (x + w - 44, y + 22)], fill=(110, 110, 120))
    for wy in (y + 30, y + 38):
        d.rectangle([x + 17, wy, x + 28, wy + 3], fill=(240, 210, 110))
    # cracked ground
    d.rectangle([x, y + h - 14, x + w, y + h - 8], fill=(200, 190, 165))
    d.line([(x + 60, y + h - 14), (x + 72, y + h - 10), (x + 64, y + h - 8)],
           fill=(90, 80, 70), width=2)
    d.line([(x + 130, y + h - 14), (x + 122, y + h - 10), (x + 132, y + h - 8)],
           fill=(90, 80, 70), width=2)
    # seismograph paper strip
    d.rectangle([x + 6, y + 6, x + w - 6, y + 22], fill=(255, 253, 247),
                outline=(150, 140, 120))
    pts = [(x + 10, y + 14), (x + 26, y + 14), (x + 32, y + 9),
           (x + 38, y + 19), (x + 46, y + 12), (x + 54, y + 17),
           (x + 62, y + 10), (x + 72, y + 19), (x + 82, y + 13),
           (x + 92, y + 15), (x + 104, y + 9), (x + 112, y + 19),
           (x + 122, y + 12), (x + 134, y + 15), (x + 150, y + 11),
           (x + 162, y + 17), (x + w - 10, y + 14)]
    d.line(pts, fill=RED, width=2)
    d.rectangle([x + w - 56, y + 2, x + w - 12, y + 14], fill=(26, 26, 26))
    d.text((x + w - 51, y + 4), "M7.5", font=font(10, bold=True, serif=False),
           fill=(255, 255, 255))
    # tsunami wave
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(43, 74, 111))
    for k in range(3):
        d.arc([x + k * 66 - 8, y + h - 12, x + k * 66 + 24, y + h + 4],
              start=180, end=360, fill=(255, 255, 255), width=2)


def sc_parliament(d, x, y, w, h):
    # Lok Sabha: pale sky, sun, a sandstone parliament block with a
    # central dome, a row of columns, a tricolour flag, steps and a
    # small crowd at the base.
    d.rectangle([x, y, x + w, y + h], fill=(238, 230, 210))
    d.ellipse([x + w - 32, y + 6, x + w - 12, y + 26], fill=(240, 200, 110))
    d.ellipse([x + 8, y + 10, x + 40, y + 20], fill=(255, 255, 255))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(150, 165, 130))
    cx = x + w // 2
    # flag pole + tricolour
    d.line([(cx, y + 2), (cx, y + 16)], fill=(90, 70, 50), width=2)
    d.polygon([(cx, y + 2), (cx + 16, y + 5), (cx, y + 8)], fill=(200, 120, 40))
    d.polygon([(cx, y + 5), (cx + 16, y + 5), (cx, y + 8)], fill=(240, 240, 235))
    # dome
    d.pieslice([cx - 24, y + 2, cx + 24, y + 38], start=180, end=360,
               fill=(164, 31, 34))
    d.rectangle([cx - 24, y + 18, cx + 24, y + 24], fill=(120, 20, 24))
    # main block with columns
    d.rectangle([x + 16, y + 24, x + w - 16, y + h - 12],
                fill=(196, 160, 120))
    d.rectangle([x + 16, y + 24, x + w - 16, y + 28], fill=(170, 135, 95))
    for i in range(6):
        colx = x + 26 + i * 26
        d.rectangle([colx, y + 30, colx + 7, y + h - 12], fill=(240, 226, 200))
        d.rectangle([colx - 1, y + 28, colx + 8, y + 30], fill=(240, 226, 200))
    d.rectangle([cx - 12, y + h - 26, cx + 12, y + h - 12], fill=(70, 50, 40))
    # terrace band at the base
    d.rectangle([x + 16, y + h - 12, x + w - 16, y + h - 8],
                fill=(140, 120, 90))
    # crowd dots
    for px, py in [(24, h - 8), (36, h - 6), (w - 28, h - 8), (w - 40, h - 6),
                   (52, h - 7), (w - 56, h - 7)]:
        d.ellipse([x + px - 2, y + py, x + px + 2, y + py + 4],
                  fill=(60, 50, 45))
        d.rectangle([x + px - 3, y + py + 4, x + px + 3, y + py + 8],
                    fill=(60, 50, 45))


def sc_megaphone(d, x, y, w, h):
    # 'Slopaganda': a big red megaphone on the left, bold sound arcs,
    # floating speech bubbles with AI marks, and a small crowd of
    # listeners silhouetted along the bottom.
    d.rectangle([x, y, x + w, y + h], fill=(234, 228, 214))
    mid = y + h // 2 - 2
    d.polygon([(x + 16, mid - 8), (x + 16, mid + 12),
               (x + 46, mid + 26), (x + 46, mid - 22)], fill=(164, 31, 34))
    d.polygon([(x + 46, mid - 22), (x + 94, y + 4),
               (x + 94, y + h - 4), (x + 46, mid + 26)], fill=(200, 70, 70))
    d.ellipse([x + 90, y + 4, x + 102, y + h - 4], fill=(164, 31, 34))
    d.rectangle([x + 10, mid - 9, x + 18, mid + 14], fill=(90, 90, 90))
    d.rectangle([x + 18, mid + 12, x + 30, mid + 26], fill=(90, 90, 90))
    for r in (16, 20, 24):
        d.arc([x + 98, mid - r, x + 98 + 2 * r, mid + r], start=270,
              end=90, fill=(43, 74, 111), width=3)
    # crowd along the bottom
    for px in range(x + 12, x + w - 8, 16):
        d.ellipse([px - 3, y + h - 18, px + 3, y + h - 12], fill=(70, 60, 55))
        d.polygon([(px - 5, y + h - 12), (px + 5, y + h - 12),
                   (px + 3, y + h - 2), (px - 3, y + h - 2)], fill=(70, 60, 55))
    d.rectangle([x, y + h - 2, x + w, y + h], fill=(70, 60, 55))
    # speech bubbles on top, clear of the megaphone mouth
    d.ellipse([x + w - 60, y + 4, x + w - 8, y + 34], fill=(255, 255, 255),
              outline=(43, 74, 111), width=2)
    d.text((x + w - 52, y + 10), "AI", font=font(13, bold=True, serif=False),
           fill=BLUE)
    d.ellipse([x + 52, y + 2, x + 86, y + 24], fill=(255, 255, 255),
              outline=(164, 31, 34), width=2)
    d.text((x + 59, y + 7), "AI", font=font(11, bold=True, serif=False),
           fill=RED)


def sc_bridge(d, x, y, w, h):
    # The Wallis Annenberg ecoduct: green hills on both sides, a wide
    # planted arch bridge across the middle, a deer and a mountain lion
    # crossing it, and a freeway with cars running underneath.
    d.rectangle([x, y, x + w, y + h], fill=(214, 226, 200))
    d.ellipse([x + 12, y + 6, x + 28, y + 22], fill=(240, 200, 90))
    d.ellipse([x + w - 42, y + 4, x + w - 30, y + 16], fill=(240, 240, 240))
    d.ellipse([x + w - 56, y + 10, x + w - 38, y + 20], fill=(240, 240, 240))
    # hills
    d.polygon([(x, y + 34), (x + 50, y + 14), (x + 100, y + 32),
               (x + w, y + 18), (x + w, y + 44), (x, y + 44)],
              fill=(140, 170, 110))
    # freeway below
    d.rectangle([x, y + h - 18, x + w, y + h - 6], fill=(90, 90, 96))
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(120, 120, 120))
    for k in range(5):
        d.line([(x + 12 + k * 40, y + h - 12), (x + 28 + k * 40, y + h - 12)],
               fill=(255, 255, 255), width=2)
    d.rectangle([x + 30, y + h - 26, x + 48, y + h - 18], fill=(200, 60, 60))
    d.rectangle([x + 130, y + h - 26, x + 152, y + h - 18], fill=(60, 90, 160))
    # planted arch bridge
    d.arc([x + 14, y + 8, x + w - 14, y + h + 20], start=180, end=360,
          fill=(110, 140, 90), width=16)
    d.arc([x + 14, y + 8, x + w - 14, y + h + 20], start=180, end=360,
          fill=(90, 120, 70), width=3)
    # deer on the bridge, left of centre
    cx, cy = x + w // 2 - 26, y + 22
    d.ellipse([cx - 13, cy, cx + 13, cy + 12], fill=(150, 120, 80))
    d.ellipse([cx + 9, cy - 8, cx + 19, cy + 2], fill=(150, 120, 80))
    d.line([(cx + 17, cy - 6), (cx + 25, cy - 16)], fill=(150, 120, 80), width=3)
    d.line([(cx + 25, cy - 16), (cx + 31, cy - 14)], fill=(150, 120, 80), width=2)
    d.line([(cx + 13, cy - 10), (cx + 15, cy - 17)], fill=(150, 120, 80), width=2)
    for lx in (cx - 9, cx - 1, cx + 7, cx + 12):
        d.line([(lx, cy + 10), (lx, cy + 20)], fill=(150, 120, 80), width=3)
    # mountain lion, right of centre
    lx, ly = x + w // 2 + 22, y + 26
    d.ellipse([lx - 14, ly, lx + 12, ly + 8], fill=(190, 160, 110))
    d.ellipse([lx + 10, ly - 5, lx + 20, ly + 3], fill=(190, 160, 110))
    d.line([(lx - 14, ly + 3), (lx - 24, ly - 6)], fill=(190, 160, 110), width=3)
    for fx in (lx - 10, lx - 2, lx + 6, lx + 10):
        d.line([(fx, ly + 7), (fx, ly + 14)], fill=(190, 160, 110), width=2)
    # shrubs on the bridge
    for sx, sy in [(20, 30), (w - 30, 28), (w // 2 + 48, 22)]:
        d.ellipse([x + sx, y + sy, x + sx + 12, y + sy + 8], fill=(90, 130, 70))


def sc_elephant(d, x, y, w, h):
    # Kalahari at sunset: orange sky, low sun, a flat-topped acacia,
    # dry grass tufts, and two elephants — a big one in front and a
    # smaller one behind.
    for i, col in enumerate([(244, 214, 160), (240, 196, 130), (232, 178, 110)]):
        d.rectangle([x, y + i * h // 3, x + w, y + (i + 1) * h // 3], fill=col)
    d.ellipse([x + w - 46, y + 6, x + w - 18, y + 34], fill=(250, 220, 130))
    for bx, by in [(20, 12), (36, 8), (120, 16)]:
        d.line([(x + bx, y + by), (x + bx + 5, y + by - 4),
                (x + bx + 10, y + by)], fill=(90, 80, 70), width=2)
    # acacia tree, right
    tx = x + w - 26
    d.line([(tx, y + h - 30), (tx, y + h - 48)], fill=(110, 80, 50), width=3)
    d.line([(tx, y + h - 42), (tx - 12, y + h - 50)], fill=(110, 80, 50), width=2)
    d.line([(tx, y + h - 44), (tx + 12, y + h - 52)], fill=(110, 80, 50), width=2)
    d.ellipse([tx - 22, y + h - 56, tx + 22, y + h - 46], fill=(90, 130, 70))
    # dry ground
    d.ellipse([x + 8, y + h - 14, x + w - 8, y + h - 4], fill=(200, 180, 130))
    for gx in range(x + 10, x + w - 10, 24):
        d.line([(gx, y + h - 10), (gx + 3, y + h - 16), (gx + 6, y + h - 10)],
               fill=(160, 140, 90), width=2)
    # small elephant behind, left
    sx, sy = x + 34, y + h // 2 + 6
    d.ellipse([sx - 20, sy - 8, sx + 14, sy + 6], fill=(150, 145, 138))
    d.ellipse([sx + 10, sy - 10, sx + 26, sy + 0], fill=(150, 145, 138))
    d.arc([sx + 20, sy - 2, sx + 34, sy + 16], start=300, end=120,
          fill=(150, 145, 138), width=5)
    for lx in (sx - 14, sx - 2, sx + 8):
        d.rectangle([lx, sy + 4, lx + 6, sy + 14], fill=(140, 135, 128))
    # big elephant, centre-right
    cx, cy = x + w // 2 + 16, y + h // 2 - 2
    d.ellipse([cx - 52, cy - 16, cx + 34, cy + 12], fill=(130, 125, 118))
    d.ellipse([cx + 22, cy - 20, cx + 52, cy + 0], fill=(130, 125, 118))
    d.ellipse([cx + 26, cy - 16, cx + 46, cy - 2], fill=(160, 155, 148))
    d.arc([cx + 44, cy - 2, cx + 64, cy + 26], start=300, end=120,
          fill=(130, 125, 118), width=8)
    d.ellipse([cx + 38, cy - 14, cx + 44, cy - 8], fill=(26, 26, 26))
    for lx in (cx - 44, cx - 24, cx + 2, cx + 22):
        d.rectangle([lx, cy + 8, lx + 10, cy + 22], fill=(120, 115, 108))
    d.line([(cx + 48, cy - 8), (cx + 60, cy - 2)], fill=(240, 240, 235), width=3)
    d.line([(cx - 52, cy - 4), (cx - 60, cy + 2)], fill=(120, 115, 108), width=3)


def sc_flood(d, x, y, w, h):
    # Los Angeles winter storm: dark clouds, slanting rain, a lightning
    # bolt, a house with only its roof and upper floor above the
    # floodwater, and a small orange rescue boat.
    d.rectangle([x, y, x + w, y + h], fill=(180, 196, 208))
    for cx, cy, cw in [(8, 6, 70), (90, 4, 80), (30, 16, 60)]:
        d.ellipse([x + cx, y + cy, x + cx + cw, y + cy + 14],
                  fill=(110, 120, 130))
        d.ellipse([x + cx + 14, y + cy - 2, x + cx + cw - 10, y + cy + 10],
                  fill=(110, 120, 130))
    d.polygon([(x + w - 46, y + 4), (x + w - 38, y + 14), (x + w - 44, y + 14),
               (x + w - 34, y + 26), (x + w - 44, y + 26), (x + w - 38, y + 36)],
              fill=(240, 210, 90))
    for rx in range(x + 8, x + w - 8, 18):
        d.line([(rx, y + 22), (rx - 6, y + 38)], fill=(140, 155, 170), width=2)
    # house, half-submerged
    hx0, hx1 = x + 26, x + w - 46
    d.polygon([(hx0 - 6, y + 30), (x + w // 2 - 8, y + 16),
               (hx1 + 6, y + 30)], fill=(120, 70, 50))
    d.rectangle([hx0, y + 30, hx1, y + h - 16], fill=(210, 190, 160))
    d.rectangle([x + w // 2 - 12, y + 12, x + w // 2 - 4, y + 20],
                fill=(90, 60, 45))
    for wx in (hx0 + 8, hx0 + 34, hx0 + 60):
        d.rectangle([wx, y + 34, wx + 14, y + 42], fill=(240, 220, 140),
                    outline=(90, 70, 50))
    d.rectangle([x + w // 2 - 8, y + 36, x + w // 2 + 8, y + h - 16],
                fill=(90, 70, 50))
    # floodwater with waves
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(43, 74, 111))
    for wy in (y + h - 12, y + h - 6):
        for k in range(4):
            d.arc([x + k * 52 - 6, wy - 4, x + k * 52 + 26, wy + 8],
                  start=180, end=360, fill=(200, 220, 235), width=2)
    # rescue boat, right
    bx = x + w - 42
    d.polygon([(bx, y + h - 12), (bx + 30, y + h - 12),
               (bx + 24, y + h - 5), (bx + 6, y + h - 5)], fill=(220, 110, 40))
    d.ellipse([bx + 10, y + h - 20, bx + 16, y + h - 14], fill=(40, 32, 28))
    d.rectangle([bx + 8, y + h - 14, bx + 18, y + h - 10], fill=(220, 60, 60))


SCENES = {
    "skyline": sc_skyline, "gate": sc_gate, "blast": sc_blast,
    "satellite": sc_satellite, "boat": sc_boat, "clapper": sc_clapper,
    "clinic": sc_clinic, "seismo": sc_seismo, "parliament": sc_parliament,
    "megaphone": sc_megaphone, "bridge": sc_bridge, "elephant": sc_elephant,
    "flood": sc_flood,
}

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-70, 62), (-60, 55), (-55, 47), (-65, 44), (-75, 35),
     (-80, 26), (-85, 30), (-90, 21), (-97, 16), (-105, 20), (-110, 23),
     (-117, 32), (-125, 40), (-125, 49), (-135, 58), (-155, 58), (-165, 60)],
    [(-58, 64), (-45, 60), (-30, 68), (-22, 70), (-30, 76), (-45, 76),
     (-58, 74)],
    [(-80, 9), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -54),
     (-73, -50), (-73, -37), (-70, -20), (-77, -12), (-80, -4)],
    [(-17, 15), (-10, 30), (-5, 35), (10, 37), (20, 32), (32, 31),
     (35, 28), (40, 15), (43, 11), (48, 11), (51, 12), (44, 5), (40, -5),
     (36, -18), (32, -29), (26, -34), (19, -35), (15, -27), (12, -18),
     (9, -1), (9, 4), (-8, 5), (-13, 8), (-17, 12)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (3, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (30, 70), (25, 71),
     (18, 69), (12, 65), (5, 60), (5, 58), (-2, 57), (-5, 50), (-9, 48),
     (-10, 43)],
    [(30, 70), (40, 68), (50, 69), (60, 69), (70, 72), (80, 73), (90, 75),
     (100, 77), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
     (160, 66), (170, 66), (178, 65), (170, 60), (162, 56), (158, 52),
     (150, 60), (142, 55), (140, 50), (135, 43), (130, 42), (127, 40),
     (122, 38), (120, 32), (115, 23), (109, 20), (105, 10), (100, 8),
     (98, 15), (95, 16), (92, 21), (89, 22), (86, 20), (80, 15), (77, 8),
     (75, 12), (72, 20), (66, 25), (60, 25), (57, 26), (52, 28), (48, 29),
     (44, 29), (40, 32), (36, 36), (30, 36)],
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -10),
     (125, -9), (130, -3), (135, -4), (140, -8), (138, -2), (132, 0),
     (128, 2), (122, 0), (118, 0), (112, -2), (105, 0)],
    [(120, 18), (122, 16), (124, 11), (122, 7), (120, 10)],
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32),
     (136, -35), (140, -38), (147, -39), (150, -37), (153, -27),
     (150, -22), (146, -19), (142, -11), (136, -12), (132, -12),
     (126, -14), (122, -17), (118, -20)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
     (-2, 50)],
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 41), (143, 43),
     (145, 44), (142, 42), (140, 36), (137, 34), (133, 33), (130, 33)],
    [(167, -45), (170, -43), (174, -41), (176, -38), (178, -37),
     (175, -40), (172, -43), (168, -46)],
]


# ---------------------------------------------------------------- layout

def load_data():
    with open(HERE / "news.json", encoding="utf-8") as fh:
        return json.load(fh)


def scene_by_id(stories):
    return {s["id"]: s for s in stories if s.get("scene")}


def status_badge(d, x, y, status):
    return badge(d, x, y, status, STATUS_FILL[status],
                 font(8, bold=True, serif=False))


def source_line(d, s, x, y, width):
    txt = "%s · %s" % (s["source"], s["date"])
    d.text((x, y), txt, font=font(8.5, serif=False), fill=GREY)


def draw_summary_bold(d, text, x, y, width, max_lines, fnt=None, leading=11):
    """Summary whose first four words are bold (the key-fact lead, as
    on the reference front page). Returns y after the last line."""
    if fnt is None:
        fnt = font(9.5)
    fb = font(9.5, bold=True)
    words = text.split()
    n = min(4, len(words))
    lead = " ".join(words[:n])
    rest = words[n:]
    if not rest:
        d.text((x, y), lead, font=fb, fill=INK)
        return y + leading
    lead_w = d.textlength(lead + " ", font=fb)
    lines, cur = [], ""
    for wd in rest:
        trial = (cur + " " + wd).strip()
        lim = width - lead_w if not lines else width
        if d.textlength(trial, font=fnt) <= lim:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    lines = lines[:max_lines]
    yy = y
    if lines:
        d.text((x, yy), lead, font=fb, fill=INK)
        d.text((x + lead_w, yy), lines[0], font=fnt, fill=INK)
        yy += leading
        for ln in lines[1:]:
            d.text((x, yy), ln, font=fnt, fill=INK)
            yy += leading
    return yy


def lead_timeline(d, x, y, w):
    """Mini timeline of Buffett's life inside the lead column:
    1930 born, 1965 takes Berkshire, 2025 retires as CEO, 2026 dies
    at 96. All four facts are verified (Berkshire press release,
    Reuters/BBC/CNN coverage). Returns y after the block."""
    nodes = [("1930", "Born in Omaha"), ("1965", "Takes Berkshire"),
             ("2025", "Retires as CEO"), ("2026", "Dies at 96")]
    d.line([(x + 6, y + 16), (x + w - 6, y + 16)], fill=LINE, width=2)
    seg = w / 4.0
    for i, (yr, lab) in enumerate(nodes):
        cx = x + seg * i + seg / 2.0
        d.ellipse([cx - 4, y + 12, cx + 4, y + 20], fill=RED,
                  outline=(255, 255, 255), width=1)
        f_yr = font(10, bold=True, serif=False)
        tw = d.textlength(yr, font=f_yr)
        d.text((cx - tw / 2, y), yr, font=f_yr, fill=INK)
        f_lab = font(8.5, serif=False)
        lines = wrap(d, lab, f_lab, seg - 8)
        draw_lines(d, lines[:2], cx - (seg - 8) / 2, y + 24, f_lab,
                   fill=GREY, leading=10)
    return y + 46


def scene_card(d, s, x, y, w, h):
    """Reference-style grid card: illustration on top with the number
    badge, status badge and tag overlaid; region line; bold headline;
    summary with a bold key-fact lead; source line at the bottom."""
    d.rectangle([x, y, x + w, y + h], outline=LINE, fill=CARD)
    ih = 56
    SCENES[s["scene"]](d, x + 4, y + 4, w - 8, ih)
    num_badge(d, x + 14, y + 14, s["id"])
    status_badge(d, x + 26, y + 5, s["status"])
    tag = s["tag"]
    f_tag = font(8, bold=True, serif=False)
    tw = int(d.textlength(tag, font=f_tag)) + 10
    d.rectangle([x + w - 4 - tw, y + 5, x + w - 4, y + 5 + 15], fill=INK)
    d.text((x + w - 4 - tw + 5, y + 8), tag, font=f_tag, fill=(255, 255, 255))
    d.text((x + 6, y + ih + 9), "%s · %s" % (s["region"].upper(), s["place"]),
           font=font(8.5, bold=True, serif=False), fill=RED)
    head = wrap(d, s["headline"], font(11.5, bold=True), w - 12)
    draw_lines(d, head[:2], x + 6, y + ih + 21, font(11.5, bold=True), leading=12)
    draw_summary_bold(d, s["summary"], x + 6, y + ih + 45, w - 12, 2)
    source_line(d, s, x + 6, y + h - 12, w - 12)


def draw_map(d, scenes, x, y, w, h):
    # v7: a rich blue-ocean map, not a pale box. Vertical ocean
    # gradient, thin white graticule, warm land with a darker coast,
    # a small compass rose over the empty Pacific, and big red pins
    # with white rings so every numbered scene reads at a glance.
    top = (168, 204, 228)
    bot = (108, 166, 210)
    for yy in range(h):
        t = yy / max(1, h - 1)
        fill = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        d.line([(x, y + yy), (x + w, y + yy)], fill=fill)
    def proj(lon, lat):
        lat = max(-55.0, min(75.0, lat))
        return (x + (lon + 180.0) / 360.0 * w,
                y + (75.0 - lat) / 130.0 * h)
    for lon in range(-150, 181, 30):
        gx = x + (lon + 180.0) / 360.0 * w
        d.line([(gx, y), (gx, y + h)], fill=(205, 226, 240), width=1)
    for lat in (-45, -15, 15, 45):
        gy = y + (75.0 - lat) / 130.0 * h
        d.line([(x, gy), (x + w, gy)], fill=(205, 226, 240), width=1)
    for cont in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in cont], fill=(222, 206, 168),
                  outline=(176, 152, 110))
    # compass rose, bottom-left over the empty Pacific
    cx, cy = x + 30, y + h - 30
    d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15],
              outline=(255, 255, 255), width=1)
    d.polygon([(cx, cy - 12), (cx + 3, cy), (cx, cy + 12), (cx - 3, cy)],
              fill=(255, 255, 255))
    d.polygon([(cx - 12, cy), (cx, cy - 3), (cx + 12, cy), (cx, cy + 3)],
              fill=(255, 255, 255))
    d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=INK)
    d.text((cx - 3, cy - 26), "N", font=font(9, bold=True, serif=False),
           fill=(255, 255, 255))
    # Pins are nudged apart where places nearly coincide on the small
    # box (Oxford/London, California/Los Angeles, orbit/Beijing), and
    # clamped inside the box so no pin crosses its outline.
    offsets = {4: (-2, -14), 12: (-16, 3), 15: (-14, -6), 17: (14, 6)}
    for sid, s in sorted(scenes.items()):
        px, py = proj(s["lon"], s["lat"])
        dx, dy = offsets.get(sid, (0, 0))
        px, py = px + dx, py + dy
        r = 8
        px = min(max(px, x + r + 4), x + w - r - 4)
        py = min(max(py, y + r + 4), y + h - r - 4)
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=(255, 255, 255), width=2)
        num = str(sid)
        fnt = font(10 if sid >= 10 else 11, bold=True, serif=False)
        tw = d.textlength(num, font=fnt)
        d.text((px - tw / 2, py - r + 2), num, font=fnt, fill=(255, 255, 255))


def render(data):
    """v8: full-layout redesign following the 28 Nov reference front
    page. Dark masthead bar with title left and stats right; big serif
    date; italic red deck; single-line UTC timeline strip; lead row in
    three columns (big Omaha illustration + caption | headline + data
    timeline + summary | map box on the top right with its legend
    below, in the same column); 4x3 scene grid; numbered ALSO ON in
    three columns; red-outlined DATE CHECK box; badge-legend footer.
    The old middle map band is gone: the grid rises to fill that space,
    and the map sits at the top right, parallel to the lead (user's
    08:11 clarification)."""
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, W - 9, H - 9], outline=INK, width=2)
    d.rectangle([12, 12, W - 13, H - 13], outline=INK, width=1)

    stories = data["stories"]
    scenes = scene_by_id(stories)
    n_regions = len({s["region"] for s in stories})
    n_fields = len({s["field"] for s in stories})

    # ---- masthead: dark bar, title left, stats right (reference)
    NAVY = (26, 32, 48)
    d.rectangle([16, 14, W - 16, 46], fill=NAVY)
    d.text((24, 19), data["meta"]["paper"], font=font(20, bold=True),
           fill=(255, 255, 255))
    stats = "%d STORIES · %d REGIONS · %d FIELDS · %d SCENES · ALL HAPPENED OR FIRST REPORTED ON THU 3 DEC 2026" % (
        len(stories), n_regions, n_fields, len(scenes))
    f_stats = font(9.5, serif=False)
    tw = d.textlength(stats, font=f_stats)
    d.text((W - 24 - tw, 22), stats, font=f_stats, fill=(255, 255, 255))

    # ---- big serif date + italic red deck
    date = data["meta"]["date"].upper()
    f_date = font(34, bold=True)
    tw = d.textlength(date, font=f_date)
    d.text(((W - tw) / 2, 52), date, font=f_date, fill=INK)
    deck = data["meta"]["deck"]
    f_deck = font(19, italic=True)
    tw = d.textlength(deck, font=f_deck)
    d.text(((W - tw) / 2, 92), deck, font=f_deck, fill=RED)

    # ---- timeline strip, single line (reference): bold red times +
    # short event phrases, centred across the page
    tl_short = [("00:00 UTC", "China space weapon"),
                ("MORNING", "Kim in Beijing"),
                ("MIDDAY", "Kyiv strikes kill 24"),
                ("AFTERNOON", "Tributes for Buffett"),
                ("EVENING", "M7.5 Aleutian quake")]
    f_tt = font(10, bold=True, serif=False)
    f_tx = font(10, serif=False)
    parts = []
    total = 0
    for tm, tx in tl_short:
        w_tm = d.textlength(tm + " ", font=f_tt)
        w_tx = d.textlength(tx, font=f_tx)
        parts.append((tm, tx, w_tm, w_tx))
        total += w_tm + w_tx
    total += 4 * 22
    cx = (W - total) / 2
    for tm, tx, w_tm, w_tx in parts:
        d.text((cx, 118), tm, font=f_tt, fill=RED)
        cx += w_tm
        d.text((cx, 118), tx, font=f_tx, fill=INK)
        cx += w_tx + 22
    hline(d, 16, W - 16, 138, fill=LINE, width=1)

    # ---- lead row (three columns), y 144-372
    ly, lh = 144, 228
    lead = scenes[1]

    # col A: big Omaha illustration + caption
    ax, aw = 16, 320
    SCENES[lead["scene"]](d, ax + 6, ly + 6, aw - 12, 150)
    num_badge(d, ax + 17, ly + 17, 1)
    f_tag = font(9, bold=True, serif=False)
    tw = int(d.textlength(lead["tag"], font=f_tag)) + 12
    d.rectangle([ax + aw - 6 - tw, ly + 6, ax + aw - 6, ly + 6 + 18], fill=RED)
    d.text((ax + aw - 6 - tw + 6, ly + 10), lead["tag"], font=f_tag,
           fill=(255, 255, 255))
    cap = ("Buffett turned a failing textile mill into the $1.2 trillion "
           "Berkshire Hathaway empire — and led it for six decades.")
    cap_lines = wrap(d, cap, font(10, italic=True), aw - 12)
    draw_lines(d, cap_lines[:3], ax + 6, ly + 162, font(10, italic=True),
               fill=INK, leading=12)

    # col B: region, headline, data timeline, summary, source
    bx, bw = 344, 320
    d.text((bx, ly + 4), "OMAHA · UNITED STATES · OBITUARY",
           font=font(9, bold=True, serif=False), fill=RED)
    head = wrap(d, lead["headline"], font(25, bold=True), bw - 16)
    yy = draw_lines(d, head[:2], bx, ly + 20, font(25, bold=True), leading=28)
    yy = lead_timeline(d, bx, yy + 8, bw)
    summ = wrap(d, lead["summary"], font(11), bw - 16)
    draw_lines(d, summ[:5], bx, yy + 8, font(11), leading=13)
    d.text((bx, ly + lh - 14), "%s · %s" % (lead["source"], lead["date"]),
           font=font(8.5, serif=False), fill=GREY)
    status_badge(d, bx + 96, ly + lh - 15, lead["status"])

    # col C: map box on the top right, legend below it, same column
    cx0, cw = 672, 336
    d.text((cx0, ly + 4), "WHERE IT HAPPENED",
           font=font(11, bold=True, serif=False), fill=INK)
    d.text((cx0 + cw - d.textlength("pins = picture numbers",
                                   font=font(9, serif=False)), ly + 5),
           "pins = picture numbers", font=font(9, serif=False), fill=GREY)
    draw_map(d, scenes, cx0, ly + 20, cw, 150)
    d.rectangle([cx0, ly + 20, cx0 + cw, ly + 20 + 150], outline=INK)
    leg = sorted(scenes.values(), key=lambda z: z["id"])
    leg_cols = [leg[:5], leg[5:9], leg[9:]]
    f_leg = font(8.5, serif=False)
    f_lnum = font(8.5, bold=True, serif=False)
    for ci, col in enumerate(leg_cols):
        lx = cx0 + ci * 112
        for ri, s in enumerate(col):
            ry = ly + 176 + ri * 11
            d.text((lx, ry), str(s["id"]), font=f_lnum, fill=RED)
            nw = d.textlength(str(s["id"]) + " ", font=f_lnum)
            d.text((lx + nw, ry), s["place"], font=f_leg, fill=INK)

    # ---- scene grid 4x3 (the 12 remaining scenes), fills the space
    # where the old middle map band used to be
    grid_ids = [2, 3, 4, 5, 6, 9, 10, 11, 12, 15, 16, 17]
    cw, ch, gap = 244, 138, 5
    gy = 378
    for i, sid in enumerate(grid_ids):
        gx = 16 + (i % 4) * (cw + gap)
        gr = gy + (i // 4) * (ch + 4)
        scene_card(d, scenes[sid], gx, gr, cw, ch)

    # ---- also on: numbered, three columns
    rest = [s for s in stories if s["id"] not in scenes]
    ay = 806
    d.text((16, ay), "ALSO ON THURSDAY 3 DECEMBER — %d MORE STORIES" % len(rest),
           font=font(12, bold=True, serif=False), fill=RED)
    hline(d, 16, W - 16, ay + 17, fill=LINE, width=1)
    col_x = [16, 344, 672]
    f_num = font(10.5, bold=True, serif=False)
    f_item = font(10.5)
    f_src = font(10.5, serif=False)
    for i, s in enumerate(rest):
        col, row = i // 10, i % 10
        ix = col_x[col]
        iy = ay + 22 + row * 11
        num = "%d " % s["id"]
        nw = d.textlength(num, font=f_num)
        src = " (%s)" % s["source"].split(",")[0]
        sw = d.textlength(src, font=f_src)
        head_txt = trunc(d, s["headline"], f_item, 320 - nw - sw)
        d.text((ix, iy), num, font=f_num, fill=INK)
        d.text((ix + nw, iy), head_txt, font=f_item, fill=INK)
        d.text((ix + nw + d.textlength(head_txt, font=f_item), iy), src,
               font=f_src, fill=GREY)

    # ---- date check: red-outlined box
    dy = 940
    d.rectangle([16, dy, W - 16, dy + 28], outline=RED, width=2)
    d.rectangle([16, dy, 16 + 96, dy + 28], fill=RED)
    d.text((24, dy + 8), "DATE CHECK", font=font(9, bold=True, serif=False),
           fill=(255, 255, 255))
    dc = "left out on purpose: " + " · ".join(data["date_check"])
    dc_lines = wrap(d, dc, font(9.5, serif=False), W - 32 - 108)
    draw_lines(d, dc_lines[:2], 16 + 108, dy + 4, font(9.5, serif=False),
               fill=INK, leading=11)

    # ---- footer: badge legend + note
    fy = 978
    lx = 16
    for label, fill, note in (("OFFICIAL", INK, "an authority's word"),
                              ("CONFIRMED", GREEN, "2+ outlets"),
                              ("REPORTED", AMBER, "witnesses or one outlet"),
                              ("CLAIM", RED, "one side, unverified")):
        d.rectangle([lx, fy + 1, lx + 9, fy + 10], fill=fill)
        lx += 13
        txt = "%s = %s" % (label, note)
        d.text((lx, fy), txt, font=font(9.5, serif=False), fill=GREY)
        lx += int(d.textlength(txt, font=font(9.5, serif=False))) + 22
    note = "≈ approx. time · all art drawn"
    d.text((W - 16 - d.textlength(note, font=font(9.5, serif=False)), fy),
           note, font=font(9.5, serif=False), fill=GREY)
    return img


def main():
    data = load_data()
    img = render(data)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get(
        "OUTPUT_DIR") or "/output"
    try:
        Path(out_dir).mkdir(parents=True, exist_ok=True)
        out = Path(out_dir) / "entry.png"
        img.save(out, format="PNG", optimize=True)
    except OSError:
        out_dir = HERE / "output"
        out_dir.mkdir(parents=True, exist_ok=True)
        out = out_dir / "entry.png"
        img.save(out, format="PNG", optimize=True)
    print("wrote %s (%dx%d, %d bytes)" % (out, W, H, out.stat().st_size))


if __name__ == "__main__":
    main()
