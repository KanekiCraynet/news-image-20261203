#!/usr/bin/env python3
"""Render output/entry.png for 'The World in One Day - 3 December 2026' (v7).

v7 rebuild in the rank-1 format: dark navy masthead with a huge
serif date, a THURSDAY IN NUMBERS strip, 3 large hero cards and
10 small cards each carrying a flat-vector DRAWN SCENE on top, a
red value pill on the scene, a number disc, kicker, headline,
deck, a WHY IT MATTERS line, source + status badge, then a bottom
band with a pinned world map and 18 one-line briefs, an EXCLUDED
box and a footer with the source list and status legend.

31 stories: 13 featured (3 heroes + 10 cards) + 18 briefs.
Facts are the v7 fact spec (v7-fact-spec.md), which is SOURCES.md
with zero changes. Never printed: "Kyiv 24 dead", India
"550 -> 850", any region count, "first ever" for climate,
"9 years" alone for Kim Keon Hee, "Paris goal passed".
Kim arrived Tue 1 Dec. Climate is REPORTED . PRELIMINARY (Dec 2).

v7 QA fixes (this revision, layout/typography/scene only):
- Map legend: the false "Green = confirmed . Blue = official .
  Red = reported" line deleted (every pin is red); the true
  legend line kept at 11pt.
- Card 12 scene: big red cross on the tent, oversized saturated
  teal syringe + red-capped vial, dark tent outline.
- Card 13 sign: "TO PYONGYANG" as 9pt white bold on a dark
  backing plate slung below the train body between the wheels
  (the on-body plate sat under the value pill).
- Hero 3 headline breaks after "record" so "°C" never strands
  alone on line 2 at 24pt.
- Hero 1 scene: three different burnt houses (varied widths,
  heights, flame shapes; one collapsed roof).
- Card 4 pill: explosion burst moved onto the tower so the
  "4 HURT" pill sits top-right over plain sky.
- Map: pins r7 -> r10 with 10pt numbers; star and thermometer
  markers enlarged 1.5x.
- 300px legibility: strip captions 12pt bold condensed with
  single short date tags; hero scenes 90px funding 24pt
  headlines and 14pt decks; card headlines 15pt bold; card
  sources 11pt condensed bold; status pills 11pt.
- Briefs 14/15: Dec-2 datelines restored (source-carried, as
  in briefs 25/31). Brief 19: "not independently confirmed"
  restored. No story cut, no fact changed.
- Space scene: the Earth arc no longer bleeds into the
  headline zone; senate dome clipped to the scene box.

Scene code adapts the v4 renderer (cf7f8731): same motifs and
compositions, re-laid-out for the rank-1 card sizes. Pillow only,
no network, no randomness, no timestamps. Two runs produce
byte-identical output.

Run from the repo root:  python3 draw_entry.py  ->  output/entry.png
(1024x1024 RGB, under 1 MiB.)
"""

import hashlib
import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join("output", "entry.png")

# ---- palette ----
CREAM = (247, 242, 231)
NAVY = (11, 30, 58)
NAVY2 = (16, 34, 64)
GOLD = (212, 160, 23)
RED = (192, 57, 43)
GREEN = (30, 122, 52)
BLUE = (31, 95, 168)
INK = (26, 26, 26)
GREY = (90, 90, 90)
WHITE = (255, 255, 255)
LIGHT = (239, 231, 211)
BEIGE = (216, 200, 155)
TEAL = (42, 157, 143)
ORANGE = (230, 126, 34)

# ---- fonts ----
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_CB = "/usr/share/fonts/truetype/noto/NotoSans-CondensedBold.ttf"
SANS_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"

_cache = {}


def font(path, size):
    """Cached truetype loader."""
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def width(draw, text, fnt):
    return draw.textbbox((0, 0), text, font=fnt)[2]


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; every returned line fits max_width.
    An explicit newline in text forces a line break."""
    lines = []
    for chunk in text.split("\n"):
        current = ""
        for word in chunk.split():
            trial = word if not current else current + " " + word
            if width(draw, trial, fnt) <= max_width or not current:
                current = trial
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
    return lines


def wrapped(draw, text, fnt, max_width, max_lines, what):
    """Wrap and assert the line cap; never truncate, never ellipsise."""
    lines = wrap(draw, text, fnt, max_width)
    assert len(lines) <= max_lines, (
        f"{what}: {len(lines)} lines > max {max_lines}: {lines!r}")
    return lines


def one_line(draw, text, fnt, max_width, what):
    """Assert a one-liner fits its slot; never truncate."""
    w = width(draw, text, fnt)
    assert w <= max_width, f"{what}: {w}px > {max_width}px: {text!r}"
    return text


def stack(draw, x, y, lines, fnt, fill, leading):
    """Draw left-aligned lines top-down; return y below the last."""
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def rich_wrap(draw, segments, max_width, max_lines, what):
    """Wrap coloured text. segments is a list of (text, font, fill);
    words keep their segment's font and colour across line breaks.
    Returns lines: each a list of (word, font, fill)."""
    words = []
    for text, fnt, fill in segments:
        for word in text.split(" "):
            if word:
                words.append((word, fnt, fill))
    lines, cur, cur_w = [], [], 0
    for word, fnt, fill in words:
        ww = width(draw, word, fnt)
        sw = width(draw, " ", fnt) if cur else 0
        if cur and cur_w + sw + ww > max_width:
            lines.append(cur)
            cur, cur_w = [(word, fnt, fill)], ww
        else:
            cur.append((word, fnt, fill))
            cur_w += sw + ww
    if cur:
        lines.append(cur)
    assert len(lines) <= max_lines, (
        f"{what}: {len(lines)} lines > max {max_lines}: {lines!r}")
    return lines


def draw_rich(draw, x, y, lines, leading):
    """Draw rich_wrap lines; return y below the last."""
    for line in lines:
        xx = x
        for i, (word, fnt, fill) in enumerate(line):
            if i:
                xx += width(draw, " ", fnt)
            draw.text((xx, y), word, font=fnt, fill=fill)
            xx += width(draw, word, fnt)
        y += leading
    return y


def pill(draw, x, y, text, color, size=11, right=None):
    """Rounded status/value pill; x is left edge unless right given."""
    fnt = font(SANS_B, size)
    tw = width(draw, text, fnt)
    pad, hgt = 7, size + 8
    if right is not None:
        x = right - (tw + pad * 2)
    draw.rounded_rectangle([x, y, x + tw + pad * 2, y + hgt],
                           radius=hgt // 2, fill=color)
    draw.text((x + pad, y + 3), text, font=fnt, fill=WHITE)
    return x + tw + pad * 2


def disc(draw, cx, cy, text, r=10, size=10):
    """Red number disc (rank-1 style) on a scene corner."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
                 outline=WHITE, width=1)
    draw.text((cx, cy), text, font=font(SANS_B, size), fill=WHITE,
              anchor="mm")


STATUS_COLORS = {"CONFIRMED": GREEN, "REPORTED": RED, "OFFICIAL": BLUE}


# =====================================================================
# SCENES — flat-vector editorial drawings, adapted from the v4
# renderer. No photos, no gore, no bodies, no real faces.
# Hero scenes are 326x90; card scenes are 194x38. Every element
# stays inside its scene box.
# =====================================================================

def scene_hero_papua(draw, x, y, w, h):
    """Night street in Jayapura, 326x90: three DIFFERENT burnt
    house frames (varied widths/heights, distinct flame shapes,
    one collapsed roof), a small crowd silhouette in the
    distance, smoke columns against a deep-blue sky."""
    draw.rectangle([x, y, x + w, y + h], fill=NAVY2)
    for sx, sy in [(x + 18, y + 8), (x + 90, y + 14), (x + 170, y + 6),
                   (x + 250, y + 10), (x + 310, y + 16)]:
        draw.ellipse([sx, sy, sx + 3, sy + 3], fill=WHITE)
    # smoke columns
    for sx, sw in [(x + 52, 16), (x + 168, 20), (x + 268, 14)]:
        draw.rectangle([sx, y + 4, sx + sw, y + 48], fill=(52, 62, 78))
        draw.ellipse([sx - 3, y + 2, sx + sw + 3, y + 14], fill=(52, 62, 78))
    # ground
    draw.rectangle([x, y + 68, x + w, y + h], fill=(12, 18, 34))
    # house 1: wide, low roof
    hx, hw = x + 18, 70
    draw.rectangle([hx, y + 44, hx + hw, y + 70], fill=(74, 48, 32))
    draw.polygon([(hx - 6, y + 44), (hx + hw // 2, y + 28),
                  (hx + hw + 6, y + 44)], fill=(52, 34, 24))
    draw.rectangle([hx + 10, y + 54, hx + 24, y + 70], fill=(20, 12, 8))
    draw.rectangle([hx + hw - 24, y + 54, hx + hw - 10, y + 70],
                   fill=(20, 12, 8))
    # flame A: wide, low, double-peaked
    draw.polygon([(hx + 24, y + 70), (hx + 30, y + 52), (hx + 36, y + 62),
                  (hx + 42, y + 50), (hx + 48, y + 60), (hx + 54, y + 70)],
                 fill=ORANGE)
    draw.polygon([(hx + 32, y + 70), (hx + 38, y + 58), (hx + 44, y + 70)],
                 fill=(255, 220, 80))
    # house 2: tall, narrow, steep roof
    hx, hw = x + 128, 92
    draw.rectangle([hx, y + 38, hx + hw, y + 70], fill=(74, 48, 32))
    draw.polygon([(hx - 6, y + 38), (hx + hw // 2, y + 20),
                  (hx + hw + 6, y + 38)], fill=(52, 34, 24))
    draw.rectangle([hx + 12, y + 50, hx + 28, y + 70], fill=(20, 12, 8))
    draw.rectangle([hx + hw - 28, y + 50, hx + hw - 12, y + 70],
                   fill=(20, 12, 8))
    # flame B: tall, thin, single spike
    draw.polygon([(hx + 34, y + 70), (hx + 40, y + 42), (hx + 44, y + 56),
                  (hx + 48, y + 40), (hx + 54, y + 70)], fill=ORANGE)
    draw.polygon([(hx + 40, y + 70), (hx + 44, y + 52), (hx + 48, y + 70)],
                 fill=(255, 220, 80))
    # house 3: short, COLLAPSED roof (sagging middle)
    hx, hw = x + 248, 60
    draw.rectangle([hx, y + 48, hx + hw, y + 70], fill=(74, 48, 32))
    draw.polygon([(hx - 6, y + 48), (hx + 18, y + 36), (hx + 28, y + 44),
                  (hx + 40, y + 38), (hx + hw + 6, y + 48)],
                 fill=(52, 34, 24))
    draw.rectangle([hx + 8, y + 58, hx + 20, y + 70], fill=(20, 12, 8))
    draw.rectangle([hx + hw - 20, y + 58, hx + hw - 8, y + 70],
                   fill=(20, 12, 8))
    # flame C: medium, forked, leaning right
    draw.polygon([(hx + 14, y + 70), (hx + 20, y + 54), (hx + 24, y + 64),
                  (hx + 30, y + 52), (hx + 36, y + 62), (hx + 42, y + 70)],
                 fill=ORANGE)
    draw.polygon([(hx + 22, y + 70), (hx + 28, y + 60), (hx + 34, y + 70)],
                 fill=(255, 220, 80))
    # distant crowd silhouettes between the houses
    for cx in range(x + 98, x + 118, 5):
        draw.ellipse([cx, y + 60, cx + 3, y + 63], fill=(8, 12, 24))
        draw.rectangle([cx, y + 63, cx + 3, y + 69], fill=(8, 12, 24))
    for cx in range(x + 226, x + 242, 5):
        draw.ellipse([cx, y + 60, cx + 3, y + 63], fill=(8, 12, 24))
        draw.rectangle([cx, y + 63, cx + 3, y + 69], fill=(8, 12, 24))


def scene_hero_mall(draw, x, y, w, h):
    """Daytime shopping centre, 326x90: flat roof, a smoke trail
    arcing down to the roof, orange fire and grey smoke from the
    roof, shopfront awnings below, a blue-and-yellow flag detail."""
    draw.rectangle([x, y, x + w, y + h], fill=(168, 198, 224))
    draw.ellipse([x + 268, y + 6, x + 296, y + 26], fill=(255, 240, 170))
    # smoke trail arcing down from top-right to the roof
    for tx, ty, tr in [(x + 300, y + 4, 5), (x + 288, y + 12, 7),
                       (x + 272, y + 22, 9), (x + 252, y + 32, 10),
                       (x + 228, y + 40, 11), (x + 204, y + 46, 11)]:
        draw.ellipse([tx - tr, ty - tr, tx + tr, ty + tr],
                     fill=(120, 120, 125))
    # shopping centre: long cream block, flat roof, window band
    bx, by, bw = x + 24, y + 50, w - 48
    draw.rectangle([bx, by, bx + bw, y + h], fill=(240, 232, 210))
    draw.rectangle([bx - 4, by - 4, bx + bw + 4, by + 2], fill=(200, 190, 165))
    for i in range(7):
        wx = bx + 12 + i * 38
        draw.rectangle([wx, by + 8, wx + 24, by + 20], fill=(90, 140, 190))
    # shopfront awnings
    for i in range(4):
        ax = bx + 10 + i * 72
        for s in range(4):
            col = RED if s % 2 == 0 else WHITE
            draw.rectangle([ax + s * 15, y + h - 14, ax + s * 15 + 15,
                            y + h - 2], fill=col)
        draw.rectangle([ax, y + h - 16, ax + 60, y + h - 14], fill=INK)
    # fire + smoke from the roof
    fx, fy = x + 190, y + 50
    draw.polygon([(fx, fy), (fx + 10, fy - 16), (fx + 18, fy - 4),
                  (fx + 28, fy - 18), (fx + 36, fy)], fill=ORANGE)
    draw.polygon([(fx + 10, fy), (fx + 18, fy - 10), (fx + 26, fy)],
                 fill=(255, 220, 80))
    for sx, sy, sr in [(x + 216, y + 30, 10), (x + 232, y + 22, 12),
                       (x + 250, y + 14, 9)]:
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr],
                     fill=(110, 110, 115))
    # Ukrainian flag on a pole at the left
    draw.rectangle([x + 10, y + 54, x + 12, y + h - 2], fill=INK)
    draw.rectangle([x + 12, y + 54, x + 36, y + 62], fill=(0, 87, 183))
    draw.rectangle([x + 12, y + 62, x + 36, y + 70], fill=(255, 215, 0))


def scene_hero_climate(draw, x, y, w, h):
    """Dark-navy chart panel, 326x90: ascending bars 1990 -> 2026
    in teal to red, dashed white 2 C line, big white value, gold
    sub-line. A bar chart, not a paragraph. (v4 scene_climate,
    re-laid-out for 90px height.)"""
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    # value starts at x+28 so the number disc in the corner
    # never covers the leading "+"
    draw.text((x + 28, y + 2), "+2.05 \u00b0C", font=font(SANS_B, 34),
              fill=WHITE)
    draw.text((x + 12, y + 38), "15 DAYS AT OR ABOVE 2 \u00b0C \u00b7 PRELIMINARY",
              font=font(SANS_B, 11), fill=GOLD)
    # dashed 2 C line with its label clear of the bars
    ly = y + 56
    for dx in range(x + 12, x + w - 12, 14):
        draw.line([dx, ly, dx + 8, ly], fill=WHITE, width=2)
    draw.text((x + w - 52, y + 44), "2 \u00b0C", font=font(SANS_B, 11),
              fill=WHITE)
    # ascending bars 1990 -> 2026, baseline y+80
    base = y + 80
    bw = 26
    cols = [TEAL, TEAL, (80, 170, 120), (200, 170, 60), (220, 140, 40),
            ORANGE, (220, 90, 40), RED, RED]
    for i in range(9):
        bh = 5 + i * 2
        bx = x + 12 + i * (bw + 6)
        draw.rectangle([bx, base - bh, bx + bw, base], fill=cols[i])
    draw.text((x + 12, y + 80), "1990", font=font(SANS_B, 9), fill=WHITE)
    draw.text((x + w - 40, y + 80), "2026", font=font(SANS_B, 9),
              fill=WHITE)


def card_scene(draw, kind, x, y, w, h):
    """Small flat scene for a story card (194x38). Motifs from the
    v4 card_scene, re-laid-out for this size. Every element stays
    inside the scene box."""
    if kind == "riyadh":
        draw.rectangle([x, y, x + w, y + h], fill=(30, 50, 90))
        for bx, bh in [(8, 26), (34, 34), (66, 22), (96, 30)]:
            draw.rectangle([x + bx, y + h - bh, x + bx + 24, y + h],
                           fill=(200, 200, 190))
            draw.rectangle([x + bx + 4, y + h - bh + 4, x + bx + 8,
                            y + h - bh + 8], fill=(255, 220, 90))
        # explosion burst on the tower's upper floors; the
        # top-right sky stays clear for the value pill
        draw.ellipse([x + 92, y + 2, x + 128, y + 34], fill=ORANGE)
        draw.ellipse([x + 102, y + 10, x + 118, y + 26],
                     fill=(255, 220, 80))
    elif kind == "gaza":
        draw.rectangle([x, y, x + w, y + h], fill=(120, 150, 180))
        for tx in (10, 70, 130):
            draw.polygon([(x + tx, y + h), (x + tx + 26, y + 12),
                          (x + tx + 52, y + h)], fill=(240, 230, 200))
            draw.line([x + tx + 26, y + 12, x + tx + 26, y + h],
                      fill=(200, 190, 160), width=1)
        for rx in (30, 80, 140, 170):
            draw.line([x + rx, y + 4, x + rx - 4, y + 16], fill=WHITE,
                      width=2)
        draw.rectangle([x, y + h - 6, x + w, y + h], fill=(90, 130, 170))
    elif kind == "boat":
        draw.rectangle([x, y, x + w, y + h], fill=(140, 180, 210))
        draw.rectangle([x, y, x + w, y + 16], fill=(230, 150, 70))
        draw.rectangle([x, y + 16, x + w, y + h], fill=(30, 90, 150))
        for wx in (10, 60, 120, 170):
            draw.line([x + wx, y + 26, x + wx + 22, y + 26],
                      fill=(120, 180, 220), width=2)
        draw.polygon([(x + 80, y + 4), (x + 80, y + 24), (x + 112, y + 24)],
                     fill=WHITE)
        draw.polygon([(x + 58, y + 22), (x + 130, y + 22), (x + 120, y + 34),
                      (x + 70, y + 34)], fill=(120, 60, 30))
    elif kind == "court":
        draw.rectangle([x, y, x + w, y + h], fill=(210, 200, 180))
        draw.rectangle([x + 40, y + 10, x + w - 40, y + h],
                       fill=(240, 235, 220))
        draw.polygon([(x + 34, y + 12), (x + w // 2, y + 4),
                      (x + w - 34, y + 12)], fill=(200, 60, 50))
        for i in range(4):
            cx = x + 58 + i * 28
            draw.rectangle([cx, y + 16, cx + 8, y + h], fill=(180, 170, 150))
        # gavel, flat gold
        draw.rectangle([x + 158, y + 26, x + 184, y + 30], fill=(120, 80, 30))
        draw.rectangle([x + 166, y + 18, x + 176, y + 38], fill=(90, 60, 25))
    elif kind == "space":
        draw.rectangle([x, y, x + w, y + h], fill=(10, 16, 40))
        # Earth arc rising from the bottom edge (clipped to the
        # scene box; the v7 arc bled into the headline zone)
        cx, cy, rx, ry = x + 32, y + 36, 30, 16
        pts = [(cx + rx * math.cos(math.radians(a)),
                cy + ry * math.sin(math.radians(a)))
               for a in range(180, 361, 6)]
        pts += [(cx + rx, y + h), (cx - rx, y + h)]
        draw.polygon(pts, fill=(40, 110, 200))
        draw.ellipse([x + 20, y + 28, x + 36, y + 36], fill=(60, 160, 90))
        draw.rectangle([x + 130, y + 16, x + 150, y + 26],
                       fill=(200, 200, 200))
        draw.line([x + 110, y + 21, x + 130, y + 21], fill=GOLD, width=3)
        draw.line([x + 150, y + 21, x + 170, y + 21], fill=GOLD, width=3)
        for dx, dy in [(x + 84, y + 8), (x + 100, y + 34), (x + 176, y + 8)]:
            draw.ellipse([dx, dy, dx + 2, dy + 2], fill=WHITE)
        draw.arc([x + 96, y, x + 186, y + 44], start=200, end=340,
                 fill=GOLD, width=2)
    elif kind == "kyiv":
        # night Kyiv cityscape, opera-house-like building (v4 scene_kyiv)
        draw.rectangle([x, y, x + w, y + h], fill=NAVY2)
        for sx, sy in [(x + 14, y + 6), (x + 90, y + 4), (x + 170, y + 8)]:
            draw.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)
        hx, hy, hw, hh = x + 48, y + 14, 110, h - 14
        draw.rectangle([hx, hy, hx + hw, y + h], fill=(240, 228, 200))
        draw.polygon([(hx - 6, hy), (hx + hw // 2, hy - 8),
                      (hx + hw + 6, hy)], fill=(226, 210, 170))
        for i in range(4):
            cx = hx + 12 + i * 26
            draw.rectangle([cx, hy + 4, cx + 7, y + h], fill=(200, 182, 140))
        for i in range(3):
            wx = hx + 24 + i * 32
            draw.rectangle([wx, hy + 8, wx + 12, hy + 18],
                           fill=(255, 200, 60))
        fx, fy = x + w - 40, y + h - 18
        draw.polygon([(fx, fy + 16), (fx + 8, fy), (fx + 16, fy + 10),
                      (fx + 24, fy + 2), (fx + 30, fy + 16)], fill=ORANGE)
        draw.polygon([(fx + 8, fy + 16), (fx + 14, fy + 6),
                      (fx + 20, fy + 16)], fill=(255, 220, 80))
        draw.rectangle([x + 8, y + h - 16, x + 30, y + h - 8],
                       fill=(0, 87, 183))
        draw.rectangle([x + 8, y + h - 8, x + 30, y + h - 1],
                       fill=(255, 215, 0))
    elif kind == "rain":
        draw.rectangle([x, y, x + w, y + h], fill=(110, 120, 130))
        draw.polygon([(x, y + h), (x + 60, y + 22), (x + 130, y + h)],
                     fill=(70, 110, 70))
        draw.polygon([(x + 110, y + h), (x + 170, y + 26), (x + w, y + h)],
                     fill=(50, 90, 60))
        for rx in (20, 60, 100, 140, 175):
            draw.line([x + rx, y + 6, x + rx - 5, y + 20],
                      fill=(180, 210, 240), width=2)
        draw.rectangle([x, y + h - 8, x + w, y + h], fill=(70, 110, 140))
        draw.polygon([(x + 84, y + h - 8), (x + 112, y + h - 8),
                      (x + 106, y + h - 2), (x + 90, y + h - 2)],
                     fill=(200, 90, 60))
    elif kind == "senate":
        draw.rectangle([x, y, x + w, y + h], fill=(200, 195, 185))
        draw.ellipse([x + 76, y, x + 116, y + 18], fill=(240, 235, 220))
        draw.rectangle([x + 30, y + 16, x + w - 30, y + h],
                       fill=(245, 240, 225))
        for i in range(5):
            cx = x + 44 + i * 24
            draw.rectangle([cx, y + 20, cx + 8, y + h], fill=(180, 170, 150))
        draw.rectangle([x + 150, y + 30, x + 186, y + 36], fill=(90, 70, 50))
        draw.line([x + 168, y + 30, x + 168, y + 22], fill=INK, width=2)
        draw.ellipse([x + 165, y + 19, x + 171, y + 25], fill=INK)
    elif kind == "syringe":
        # clinic tent + oversized syringe and vial, flat teal/white.
        # Bolder than v7: big red cross on the tent, saturated
        # teal syringe, dark tent outline — must read as medical.
        draw.rectangle([x, y, x + w, y + h], fill=(230, 240, 245))
        # tent with a dark outline
        draw.polygon([(x + 8, y + h), (x + 38, y + 6), (x + 68, y + h)],
                     fill=(245, 245, 240), outline=(16, 90, 90), width=3)
        # large red cross on the tent
        draw.rectangle([x + 32, y + 14, x + 44, y + 32], fill=RED)
        draw.rectangle([x + 26, y + 20, x + 50, y + 26], fill=RED)
        # oversized syringe: saturated teal barrel, red plunger
        draw.line([x + 58, y + 26, x + 76, y + 26], fill=(120, 120, 120),
                  width=2)
        draw.rectangle([x + 76, y + 20, x + 118, y + 32],
                       fill=(0, 150, 140), outline=(10, 90, 90), width=2)
        for tx in (88, 98, 108):
            draw.line([x + tx, y + 22, x + tx, y + 30], fill=WHITE, width=1)
        draw.rectangle([x + 118, y + 24, x + 132, y + 28], fill=RED)
        draw.rectangle([x + 132, y + 20, x + 136, y + 32], fill=RED)
        # vial: red cap, glass body, teal liquid
        draw.rectangle([x + 152, y + 24, x + 166, y + 28], fill=RED)
        draw.rectangle([x + 150, y + 28, x + 168, y + h],
                       fill=(180, 200, 220), outline=(120, 140, 170), width=1)
        draw.rectangle([x + 152, y + 31, x + 166, y + 36],
                       fill=(0, 150, 140))
    elif kind == "train":
        # green train crossing a flat landscape (v4 scene_train)
        draw.rectangle([x, y, x + w, y + h], fill=(238, 164, 66))
        draw.polygon([(x, y + h), (x + 60, y + 12), (x + 120, y + h)],
                     fill=(122, 82, 48))
        draw.polygon([(x + 90, y + h), (x + 150, y + 18), (x + w, y + h)],
                     fill=(96, 64, 38))
        tx, ty, tw, th = x + 16, y + 8, w - 32, 16
        draw.rectangle([tx, ty, tx + tw, ty + th], fill=(34, 120, 60))
        draw.rectangle([tx, ty, tx + tw, ty + 4], fill=(24, 90, 44))
        # end windows only; the middle below the body carries the sign
        draw.rectangle([tx + 8, ty + 5, tx + 26, ty + 13],
                       fill=(255, 220, 90))
        draw.rectangle([tx + tw - 26, ty + 5, tx + tw - 8, ty + 13],
                       fill=(255, 220, 90))
        draw.ellipse([tx + 6, ty + th, tx + 20, ty + th + 12],
                     fill=(30, 30, 30))
        draw.ellipse([tx + tw - 20, ty + th, tx + tw - 6, ty + th + 12],
                     fill=(30, 30, 30))
        # destination sign: dark backing plate slung below the
        # train body between the wheels, white 9pt bold text
        # (was 6pt on white, cramped — and hidden by the pill)
        draw.rectangle([x + 62, y + 24, x + 154, y + 36], fill=NAVY)
        draw.text((x + 108, y + 25), "TO PYONGYANG",
                  font=font(SANS_B, 9), fill=WHITE, anchor="ma")
        # small red star badge
        sx, sy = x + 184, y + 32
        pts = []
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5
            r = 5 if k % 2 == 0 else 2
            pts.append((sx + r * math.cos(ang),
                        sy + r * math.sin(ang)))
        draw.polygon(pts, fill=RED)


HERO_SCENES = {"papua": scene_hero_papua, "mall": scene_hero_mall,
               "climate": scene_hero_climate}


# =====================================================================
# DATA — wording is the v7 fact spec, checked against SOURCES.md.
# Nothing here is invented or re-dated.
# =====================================================================

MASTHEAD_DATE = "Thursday 3 December 2026"
MASTHEAD_DECK = ("31 stories \u2014 Papua toll rises to 38, Kyiv mall hit, "
                 "November breaks 2 \u00b0C")
MASTHEAD_RIGHT = "31 SOURCED STORIES \u00b7 13 DRAWN SCENES \u00b7 18 IN BRIEF"

# (value, caption line 1, caption line 2) — caption line 2 is a
# single short date tag so the 12pt caption stays one line.
NUMBERS = [
    ("38+", "KILLED IN PAPUA", "(DEC 3)"),
    ("4", "KILLED AT KYIV MALL", "(DEC 3)"),
    ("+2.05 \u00b0C", "NOVEMBER OVER 2 \u00b0C", "(DEC 2)"),
    ("224", "FEARED DEAD AT SEA", "(DEC 1)"),
    ("20,000+", "GAZA TENTS FLOODED", "(DEC 2)"),
    ("$95.53", "BRENT CRUDE PER BARREL", "(DEC 3)"),
]

HEROES = [
    dict(num=1, scene="papua", pill="38 KILLED", kicker="ASIA \u00b7 UNREST",
         headline="38 killed in Papua",
         deck=["Ministry toll, Dec 3; earlier count 17.",
               "80 hurt, 9,172 displaced."],
         why=("Violence at independence-anniversary protests; homes and "
              "shops burned in Jayapura and Paniai."),
         source="MINISTRY VIA AMNESTY \u00b7 ONE TURN", status="REPORTED"),
    dict(num=2, scene="mall", pill="4 KILLED", kicker="EUROPE \u00b7 WAR",
         headline="Kyiv mall hit; 4 killed",
         deck=["Oasis centre, Obolon, Thursday morning.",
               "7 or more injured. \u2014 Reuters"],
         why=("A shopping mall, not a front line \u2014 the Dec-3 strike is "
              "separate from the Dec-2 wave that killed 25."),
         source="REUTERS", status="REPORTED"),
    dict(num=3, scene="climate", pill="+2.05 \u00b0C",
         kicker="GLOBAL \u00b7 CLIMATE",
         headline="First month on record\nabove 2 \u00b0C",
         deck=["November 2026, preliminary ERA5.",
               "Reported Dec 2. \u2014 Copernicus"],
         why="Preliminary data; one month is not the Paris goal.",
         source="COPERNICUS \u00b7 CNN",
         status="REPORTED \u00b7 PRELIMINARY (DEC 2)"),
]

# (number, scene, headline, deck lines, why, source, status, red pill)
CARDS = [
    (4, "riyadh", "DEBRIS HITS RIYADH TOWER",
     ["Four hurt as missile downed.", "01:59, Olaya district. \u2014 Reuters"],
     "Air defences destroyed the missile; debris hit an office tower.",
     "REUTERS \u00b7 ONE TURN", "CONFIRMED", "4 HURT"),
    (5, "gaza", "GAZA TENTS FLOODED",
     ["20,000+ tents flooded (Dec 2).", "Storm began Wed. \u2014 Gaza media office"],
     "Dec-3 update: 67 sites, 4,902 families hit; a five-year-old drowned.",
     "GAZA MEDIA OFFICE \u00b7 REUTERS", "REPORTED", "20,000+"),
    (6, "boat", "224 FEARED DEAD AT SEA",
     ["224 dead Dec 1, official says.", "395 aboard, 171 survived. \u2014 BBC"],
     "Reuters 100+, AP 50+; 224 is one local official's toll.",
     "BBC \u00b7 ONE TURN", "REPORTED", "224 DEAD"),
    (7, "court", "KIM KEON HEE TERM UPHELD",
     ["Ex-first lady's five-year term upheld.",
      "Supreme Court, Thu 3 Dec. \u2014 Reuters"],
     "Ruling is final; with a separate 19 Nov term, her total is nine years.",
     "REUTERS \u00b7 ONE TURN", "CONFIRMED", "TERM UPHELD"),
    (8, "space", "CLIPPER FLIES PAST EARTH",
     ["20:14 UTC flyby past Earth.", "Gravity assist to Jupiter. \u2014 NASA JPL"],
     "A navigation milestone, not a discovery \u2014 no new science announced.",
     "NASA JPL \u00b7 EARTHSKY", "OFFICIAL", "20:14 UTC"),
    (9, "kyiv", "RUSSIA STRIKES KILL 25",
     ["Strikes Wed 2 Dec; six at bus station.", "90+ injured. \u2014 BBC"],
     "Kyiv counts the dead today; a separate mall strike hit Thu morning.",
     "BBC \u00b7 ONE TURN", "CONFIRMED", "25 KILLED"),
    (10, "rain", "RECORD RAIN IN CALIFORNIA",
     ["10+ inches; 3 dead, Dec 1\u20132.", "Record 4.06 in at Long Beach. \u2014 AP"],
     "A slow winter storm; crews rescued hundreds.",
     "AP \u00b7 ONE TURN", "CONFIRMED", "10+ INCHES"),
    (11, "senate", "HUANG: CHIPS WERE SMUGGLED",
     ["Tells Senate some chips reached China.",
      "Hearing Thu 3 Dec, 10:00. \u2014 One Turn"],
     "Outcome, not preview: he reversed his stance on Megaspeed.",
     "ONE TURN", "REPORTED", "SMUGGLED"),
    (12, "syringe", "CONGO TRIALS EBOLA VACCINE",
     ["First doses in Bunia (Nov 30).", "6,082 dead of 12,366 cases. \u2014 RFI"],
     "No vaccine or treatment is approved for the Bundibugyo strain.",
     "RFI \u00b7 ONE TURN", "REPORTED", "6,082 DEAD"),
    (13, "train", "KIM GOES HOME FROM CHINA",
     ["Toured Tianjin, left by train.", "First state visit in 44 years. \u2014 Reuters"],
     "Agreed to deepen cooperation; wife Ri Sol-ju went too.",
     "REUTERS \u00b7 XINHUA", "CONFIRMED", "FIRST IN 44 YEARS"),
]

# (number, kicker, body, source) — rendered "N KICKER — body — source",
# tightened for fit; facts unchanged from the spec. Briefs 14/15
# carry their Dec-2 dateline in the source (as briefs 25/31 do);
# brief 19 restores "not independently confirmed".
BRIEFS = [
    (14, "NATO", "Rubio: war may spread; Poland: intercept over Ukraine.",
     "Reuters (Dec 2)"),
    (15, "POPE", "Church attacks \u2018racist\u2019; six outposts dismantled, 13 held.",
     "Al Jazeera (Dec 2)"),
    (16, "SUDAN", "UAE quits the Quad; UN: famine warnings \u2018flashing red\u2019.",
     "One Turn"),
    (17, "KENYA", "Oil flows; Turkana\u2013Mombasa, target 20,000 a day.",
     "Africanews / AFP"),
    (18, "PNG", "Bougainville vote lost 81\u201325; PM: 15-year self-rule.",
     "Guardian"),
    (19, "RUSSIA CLAIM", "918 drones downed, 66 near Moscow; not independently confirmed.",
     "Reuters"),
    (20, "INDIA", "Seats-redraw bill, women\u2019s reservation pass; opposition warns.",
     "NPR"),
    (21, "MLB", "Players locked out; owners push cap, 2027 start in doubt.",
     "BBC / CNBC"),
    (22, "FORT HOOD", "Execution set Sat 5 Dec; firing squad for Hasan.",
     "France 24"),
    (23, "OIL", "Third straight rise on Hormuz fears; Brent $95.53, WTI $87.16.",
     "CBS"),
    (24, "YEN", "Yen passes 160/dollar; US 10-year yield over 5%.",
     "Japan Times"),
    (25, "SPACE WEAPON", "Pentagon confirms China tested one in late Oct.",
     "AP (Dec 2)"),
    (26, "AUSTRALIA", "Heatwave; 40 \u00b0C forecast, Sydney (peaks 39.3 \u00b0C).",
     "BoM"),
    (27, "ICC", "Ressa ends Duterte testimony; drug-war killings began in 2016.",
     "Abogado"),
    (28, "EL SALVADOR", "500+ face mass trial; nearly 15,000 crimes.",
     "One Turn"),
    (29, "SYRIA", "Ex-general al-Hassan to France; 2013 chemical attacks.",
     "One Turn"),
    (30, "BOLIVIA", "Ex-general jailed 15 years over the 2024 coup attempt.",
     "One Turn"),
    (31, "LEBANON", "UN: reasonable grounds of war crimes; 4,000+.",
     "Reuters (Dec 1)"),
]

NOT_TEXT = (
    "NOT 3 DECEMBER \u2014 Buffett died Tue 1 Dec, aged 96 \u00b7 Epstein bill: "
    "Senate Wed 2 Dec, House 419\u20134 Tue 1 Dec \u00b7 Kyiv wave struck Wed "
    "2 Dec \u2014 the mall strike today is separate \u00b7 Kim arrived Tue "
    "1 Dec \u2014 the visit ends today"
)

FOOTER_SOURCES = (
    "Sources: BBC, CNN, Reuters, The Guardian, AP, RFI, NASA JPL, "
    "Copernicus, EarthSky, One Turn \u2014 3 Dec 2026. Drawn scenes, "
    "not photos. Original artwork."
)
FOOTER_LEGEND = (
    "CONFIRMED = 2+ outlets \u00b7 REPORTED = single outlet, aid/local tally "
    "or preliminary data \u00b7 OFFICIAL = government agency or official dataset."
)

# map pins: (story number, x, y) inside the map box; star = space,
# thermometer = global climate.
MAP_PINS = [(1, 330, 88), (2, 198, 44), (4, 220, 78), (5, 206, 70),
            (6, 170, 76), (7, 302, 52), (9, 216, 32), (10, 48, 60),
            (11, 84, 56), (12, 196, 98), (13, 280, 38)]
MAP_STAR = (150, 64)      # 8: Clipper, Atlantic flyby
MAP_THERMO = (128, 102)   # 3: climate, global

USAGE = {}


# =====================================================================
# SECTIONS
# =====================================================================

def section_masthead(draw, y):
    """Navy band, 96px: gold kicker left, counts right, huge serif
    date centred, one-line deck below it."""
    height = 96
    draw.rectangle([0, y, W, y + height], fill=NAVY)
    draw.text((12, y + 8), "THE WORLD IN ONE DAY",
              font=font(SANS_B, 13), fill=GOLD)
    rtext = MASTHEAD_RIGHT
    rf = font(SANS_B, 11)
    draw.text((W - 12 - width(draw, rtext, rf), y + 9), rtext, font=rf,
              fill=WHITE)
    draw.text((W // 2, y + 28), MASTHEAD_DATE, font=font(SERIF_B, 48),
              fill=WHITE, anchor="ma")
    one_line(draw, MASTHEAD_DECK, font(SANS_R, 13), W - 24, "masthead deck")
    draw.text((W // 2, y + 80), MASTHEAD_DECK, font=font(SANS_R, 13),
              fill=(220, 225, 235), anchor="ma")
    return y + height


def section_numbers(draw, y):
    """Navy band, 78px: 'THURSDAY IN NUMBERS' label at the left,
    then six centred columns: 26pt value, 12pt bold condensed
    caption, 12pt bold condensed date tag."""
    height = 78
    draw.rectangle([0, y, W, y + height], fill=NAVY)
    draw.text((12, y + 24), "THURSDAY", font=font(SANS_B, 12), fill=GOLD)
    draw.text((12, y + 40), "IN NUMBERS", font=font(SANS_B, 12), fill=GOLD)
    cap_fnt = font(SANS_CB, 12)
    x0, col_w = 112, 150
    for i, (value, cap1, cap2) in enumerate(NUMBERS):
        cx = x0 + i * col_w + col_w // 2
        one_line(draw, value, font(SANS_B, 26), col_w - 4,
                 f"numbers value {value!r}")
        one_line(draw, cap1, cap_fnt, col_w - 4,
                 f"numbers caption {cap1!r}")
        one_line(draw, cap2, cap_fnt, col_w - 4,
                 f"numbers caption {cap2!r}")
        draw.text((cx, y + 4), value, font=font(SANS_B, 26), fill=WHITE,
                  anchor="ma")
        draw.text((cx, y + 38), cap1, font=cap_fnt, fill=GOLD,
                  anchor="ma")
        draw.text((cx, y + 54), cap2, font=cap_fnt, fill=GOLD,
                  anchor="ma")
    return y + height


def section_heroes(draw, y):
    """Three hero cards, 326px wide, gap 11, left 12. Scene 90px,
    kicker, serif headline 24pt (max 2 lines), 2-line deck 14pt,
    WHY IT MATTERS label + why text (max 2 lines), source +
    status pill. Section height is the tallest hero."""
    col_w, gap, left = 326, 11, 12
    scene_h = 90
    head_fnt = font(SERIF, 24)
    deck_fnt = font(SANS_R, 14)
    why_fnt = font(SANS_R, 12)
    label_fnt = font(SANS_B, 11)
    kicker_fnt = font(SANS_B, 12)
    src_fnt = font(SANS_R, 11)
    heights = []
    for i, hero in enumerate(HEROES):
        x = left + i * (col_w + gap)
        HERO_SCENES[hero["scene"]](draw, x, y, col_w, scene_h)
        disc(draw, x + 14, y + 14, str(hero["num"]))
        pill(draw, 0, y + 7, hero["pill"], RED, size=11,
             right=x + col_w - 7)
        yy = y + scene_h + 6
        one_line(draw, hero["kicker"], kicker_fnt, col_w, "hero kicker")
        draw.text((x, yy), hero["kicker"], font=kicker_fnt, fill=RED)
        yy += 16
        head = wrapped(draw, hero["headline"], head_fnt, col_w, 2,
                       "hero headline")
        yy = stack(draw, x, yy, head, head_fnt, INK, 28)
        yy += 4
        for line in hero["deck"]:
            one_line(draw, line, deck_fnt, col_w, "hero deck")
        yy = stack(draw, x, yy, hero["deck"], deck_fnt, INK, 17)
        yy += 4
        draw.text((x, yy), "WHY IT MATTERS:", font=label_fnt, fill=RED)
        yy += 14
        why = wrapped(draw, hero["why"], why_fnt, col_w, 2, "hero why")
        yy = stack(draw, x, yy, why, why_fnt, INK, 15)
        yy += 5
        status = hero["status"]
        pill_size = 10 if len(status) > 12 else 11
        pill_w = (width(draw, status, font(SANS_B, pill_size)) + 14)
        src_w = width(draw, hero["source"], src_fnt)
        assert src_w + 8 + pill_w <= col_w, (
            f"hero {hero['num']} source+status too wide: "
            f"{src_w}+{pill_w} > {col_w}")
        draw.text((x, yy), hero["source"], font=src_fnt, fill=GREY)
        pill(draw, 0, yy - 2, status, STATUS_COLORS[status.split(" ")[0]],
             size=pill_size, right=x + col_w)
        heights.append(yy + 13)
    USAGE["hero_height"] = max(heights) - y
    return y + max(heights) - y


def section_cards(draw, y):
    """Two rows of five cards, 196px wide, gap 5, left 12, row
    height 159, row gap 4. Scene 38px with number disc and red
    value pill; headline 15pt bold max 2 lines; deck 10pt 2 lines;
    WHY 10pt max 2 lines with a bold red prefix; source 11pt
    condensed bold on its own line; status pill 11pt pinned at
    the bottom."""
    card_w, gap, left = 196, 5, 12
    inner = card_w - 12
    row_h, row_gap = 159, 4
    head_fnt = font(SANS_B, 15)
    deck_fnt = font(SANS_R, 10)
    why_fnt = font(SANS_R, 10)
    why_b_fnt = font(SANS_B, 10)
    src_fnt = font(SANS_CB, 11)
    max_head = 0
    for row in range(2):
        for col in range(5):
            num, kind, head, deck, why, src, status, value = \
                CARDS[row * 5 + col]
            x = left + col * (card_w + gap)
            t = y + row * (row_h + row_gap)
            draw.rectangle([x, t, x + card_w, t + row_h], fill=WHITE,
                           outline=(200, 190, 170), width=1)
            card_scene(draw, kind, x + 1, t + 1, card_w - 2, 38)
            disc(draw, x + 13, t + 13, str(num), r=9, size=9)
            pill(draw, 0, t + 6, value, RED, size=10,
                 right=x + card_w - 6)
            head_lines = wrapped(draw, head, head_fnt, inner, 2,
                                 f"card headline {head!r}")
            max_head = max(max_head, len(head_lines))
            stack(draw, x + 6, t + 42, head_lines, head_fnt, INK, 17)
            for line in deck:
                one_line(draw, line, deck_fnt, inner, "card deck")
            stack(draw, x + 6, t + 76, deck, deck_fnt, INK, 12)
            why_lines = rich_wrap(
                draw, [("WHY: ", why_b_fnt, RED), (why, why_fnt, INK)],
                inner, 2, f"card why {num}")
            draw_rich(draw, x + 6, t + 100, why_lines, 11)
            src_w = width(draw, src, src_fnt)
            assert src_w <= inner, (
                f"card {num} source too wide: {src_w} > {inner}")
            draw.text((x + 6, t + 123), src, font=src_fnt, fill=GREY)
            pill(draw, 0, t + 139, status, STATUS_COLORS[status], size=11,
                 right=x + card_w - 6)
    USAGE["card_headline_lines"] = max_head
    return y + 2 * row_h + row_gap


def section_bottom(draw, y):
    """Bottom band, 197px: world map with numbered pins 1-13 on
    the left, 18 briefs in three columns of six on the right."""
    height = 197
    head_fnt = font(SANS_B, 12)
    one_line(draw, "WHERE IT HAPPENED \u2014 13 STORIES PINNED", head_fnt,
             380, "map header")
    draw.text((12, y), "WHERE IT HAPPENED \u2014 13 STORIES PINNED",
              font=head_fnt, fill=INK)
    one_line(draw, "ALSO ON 3 DECEMBER \u2014 18 MORE", head_fnt, 620,
             "briefs header")
    draw.text((392, y), "ALSO ON 3 DECEMBER \u2014 18 MORE", font=head_fnt,
              fill=INK)
    # --- map
    mx, my, mw, mh = 12, y + 18, 360, 128
    draw.rectangle([mx, my, mx + mw, my + mh], fill=LIGHT,
                   outline=(200, 190, 170), width=1)
    for ex, ey, rx, ry in [(72, 52, 48, 26), (128, 30, 10, 7),
                           (92, 98, 20, 18), (196, 42, 22, 14),
                           (192, 84, 24, 28), (222, 74, 14, 10),
                           (272, 52, 58, 24),
                           (310, 82, 22, 8), (322, 108, 18, 9)]:
        draw.ellipse([mx + ex - rx, my + ey - ry, mx + ex + rx,
                      my + ey + ry], fill=BEIGE)
    pin_fnt = font(SANS_B, 10)
    for num, px, py in MAP_PINS:
        draw.ellipse([mx + px - 10, my + py - 10, mx + px + 10,
                      my + py + 10], fill=RED, outline=WHITE, width=1)
        draw.text((mx + px, my + py), str(num), font=pin_fnt, fill=WHITE,
                  anchor="mm")
    # star marker 8: Clipper, Atlantic flyby (1.5x)
    sx, sy = MAP_STAR
    pts = []
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5
        r = 12 if k % 2 == 0 else 5
        pts.append((mx + sx + r * math.cos(ang),
                    my + sy + r * math.sin(ang)))
    draw.polygon(pts, fill=GOLD, outline=WHITE)
    draw.text((mx + sx + 16, my + sy), "8", font=font(SANS_B, 10),
              fill=NAVY, anchor="lm")
    # thermometer marker 3: climate, global (1.5x)
    tx, ty = MAP_THERMO
    draw.rectangle([mx + tx - 3, my + ty - 18, mx + tx + 3, my + ty - 3],
                   fill=RED)
    draw.ellipse([mx + tx - 8, my + ty - 9, mx + tx + 8, my + ty + 6],
                 fill=RED, outline=WHITE, width=1)
    draw.text((mx + tx + 13, my + ty - 6), "3", font=font(SANS_B, 10),
              fill=RED, anchor="lm")
    leg_fnt = font(SANS_R, 11)
    one_line(draw, "Red pin = featured story \u00b7 star = space \u00b7 "
                   "thermometer = global", leg_fnt, 360, "map legend 1")
    draw.text((12, my + mh + 4),
              "Red pin = featured story \u00b7 star = space \u00b7 "
              "thermometer = global", font=leg_fnt, fill=INK)
    # --- briefs, three columns of six
    brief_fnt = font(SANS_R, 10)
    brief_b_fnt = font(SANS_B, 10)
    col_h = []
    for ci in range(3):
        bx = 392 + ci * 210
        yy = y + 18
        for num, kicker, body, src in BRIEFS[ci * 6:(ci + 1) * 6]:
            lines = rich_wrap(
                draw,
                [(f"{num} {kicker} \u2014 ", brief_b_fnt, RED),
                 (body + " \u2014 ", brief_fnt, INK),
                 (src, brief_fnt, GREY)],
                200, 3, f"brief {num}")
            yy = draw_rich(draw, bx, yy, lines, 11)
            yy += 2
        col_h.append(yy - (y + 18))
    USAGE["brief_col_heights"] = col_h
    assert max(col_h) <= 177, f"briefs too tall: {col_h}"
    return y + height


def section_not(draw, y):
    """Red 2px border box, 36px. Text 12pt red bold, max 2 lines."""
    height = 36
    lines = wrapped(draw, NOT_TEXT, font(SANS_B, 12), 980, 2, "NOT box")
    USAGE["not_lines"] = len(lines)
    draw.rectangle([12, y, 1012, y + height], outline=RED, width=2)
    stack(draw, 22, y + 3, lines, font(SANS_B, 12), RED, 16)
    return y + height


def section_footer(draw, y):
    """22px: centred source line 11pt bold, legend line 10pt."""
    height = 22
    one_line(draw, FOOTER_SOURCES, font(SANS_B, 11), W, "footer sources")
    one_line(draw, FOOTER_LEGEND, font(SANS_R, 10), W, "footer legend")
    draw.text((W // 2, y), FOOTER_SOURCES, font=font(SANS_B, 11),
              fill=INK, anchor="ma")
    draw.text((W // 2, y + 12), FOOTER_LEGEND, font=font(SANS_R, 10),
              fill=GREY, anchor="ma")
    return y + height


def main():
    image = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(image)
    y = 0
    y = section_masthead(draw, y)          # 96
    y += 2
    y = section_numbers(draw, y)           # 78
    y += 2
    y = section_heroes(draw, y)            # tallest hero
    y += 3
    y = section_cards(draw, y)             # 322
    y += 3
    y = section_bottom(draw, y)            # 197
    y += 2
    y = section_not(draw, y)               # 36
    y += 2
    y = section_footer(draw, y)            # 22
    assert y <= H, f"layout overflow: footer ends at y={y}, page is {H}"
    assert len(HEROES) + len(CARDS) + len(BRIEFS) == 31, \
        "story count is not 31"
    os.makedirs("output", exist_ok=True)
    image.save(OUT)
    blob = open(OUT, "rb").read()
    print(f"{OUT} {len(blob)} bytes "
          f"sha256={hashlib.sha256(blob).hexdigest()} "
          f"footer_end_y={y} usage={USAGE}")


if __name__ == "__main__":
    main()
