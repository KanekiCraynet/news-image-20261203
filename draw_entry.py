#!/usr/bin/env python3
"""Render output/entry.png: 'The World in One Day - 3 December 2026'.

A one-page illustrated front page for the make.fun news-image bounty
(3 December 2026 edition, v8 with QA fixes). The page is built entirely
with Pillow: a dark-navy masthead, a dark-navy THURSDAY IN NUMBERS band
with white bold values and gold date tags, three large hero cards and
ten small cards, every one topped by a flat-vector drawn scene (never a
photo), a pinned world map with 18 one-line briefs beside it, a 15-item
NOT 3 DECEMBER date-check box, and a footer with the source list and
the status legend.

31 stories in total: 13 featured (3 heroes + 10 cards) + 18 briefs.

Facts come from the v8 fact spec (v8-fact-spec.md), itself checked
against SOURCES.md. Nothing in this file invents or re-dates a fact:
- Hero 1 is the Ukraine toll count, "Ukraine Counts 25 Dead". 25 is the
  BBC's nationwide figure (10 in Kyiv); never "Kyiv counts 25 dead" and
  never 24, the superseded Interior Minister national count. The separate
  Thu 3 Dec Oasis mall strike (4 killed at the mall) is named in the
  Hero 1 deck only.
- Nepal's 3,915 are "declared dead", never "killed"; the flood was
  26 Aug, the declaration Thu 3 Dec.
- Sri Lanka "355 dead" is Cyclone Ditwah, Nov-Dec 2025, not 2026: it
  appears only in the DATE CHECK box, never as a story.
- Climate is REPORTED . PRELIMINARY (Dec 2), never CONFIRMED; November
  2026 is the first month on record above 2 C, never "first ever", and
  one month above 2 C does not mean the Paris goal is passed.
- Never printed: "5 killed at the mall", "3,915 killed in floods",
  India "550 -> 850", any region count, "9 years" alone for Kim Keon
  Hee, "189,000" as the prior jobless-claims week, "5 in Zaporizhzhia",
  a mall injury figure, the Kim Keon Hee forfeiture figure.

v8 QA fixes applied in this rebuild (on top of commit dea38c7):
- D1: the hero-3 climate chart's "2 C" dashed-line label no longer sits
  under the tallest red bar; it moved into the clear right margin of
  the chart, above the dashed line and clear of every bar.
- D2: strip caption 2 reads "MISSING DECLARED DEAD, NEPAL" in full;
  the caption font steps down half a point (11 -> 10.5) so it fits its
  146px slot. The "(DEC 3, NDRRMA)" date tag is kept.
- D3: briefs are specified one line each. Two of them now fit on one
  line after faithful shortening (brief 24, brief 29). The other
  sixteen cannot fit one 308px line at 9pt without dropping a fact:
  even their shortest faithful wordings measure 337-507px against the
  308px column, so they keep their full wording (see the note above
  BRIEFS) and stay on two lines. No fact was cut to chase the format.
- D4: card 5 (Papua) restores the spec deck -- line 2 ends with the
  "-- Amnesty" attribution -- and the full spec WHY, including
  "and Paniai". The WHY is set at 7.5pt so the full wording fits its
  two-line slot; the deck lines fit at 10pt unchanged.

Layout (1024x1024, RGB, under 1 MiB, deterministic: no randomness, no
network, no timestamps; two runs are byte-identical):

  masthead 86 | numbers band 66 | heroes (tallest hero) | cards 322 |
  map + briefs | NOT 3 DECEMBER box | footer 20

Run from the repo root:  python3 draw_entry.py  ->  output/entry.png
"""

import hashlib
import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join("output", "entry.png")

# ---- palette -------------------------------------------------------
CREAM = (247, 242, 231)   # page background
NAVY = (11, 30, 58)       # masthead, numbers band, climate panel
NAVY2 = (16, 34, 64)      # night scenes
GOLD = (212, 160, 23)     # masthead kicker, date tags, star marker
RED = (192, 57, 43)       # kickers, pills, discs, pins, REPORTED
GREEN = (30, 122, 52)     # CONFIRMED
BLUE = (31, 95, 168)      # OFFICIAL
INK = (26, 26, 26)        # body text
GREY = (90, 90, 90)       # sources
WHITE = (255, 255, 255)
LIGHT = (239, 231, 211)   # map background
BEIGE = (216, 200, 155)   # map land
TEAL = (42, 157, 143)     # cool end of the climate bars
ORANGE = (230, 126, 34)   # fire, warm bars

# ---- typefaces ------------------------------------------------------
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_CB = "/usr/share/fonts/truetype/noto/NotoSans-CondensedBold.ttf"
SANS_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

_fonts = {}


def fnt(path, size):
    """Truetype loader with a per-(path, size) cache."""
    key = (path, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, size)
    return _fonts[key]


def text_w(draw, text, font):
    """Pixel width of `text` in `font`."""
    return draw.textbbox((0, 0), text, font=font)[2]


def fit_size(draw, text, path, start, floor, limit):
    """Largest size from `start` down to `floor` (0.5pt steps) whose
    width fits `limit`; used where a label must fit a fixed slot."""
    size = start
    while size > floor and text_w(draw, text, fnt(path, size)) > limit:
        size -= 0.5
    return size


def greedy_wrap(draw, text, font, max_width):
    """Greedy word wrap; every returned line fits max_width.
    An explicit newline in the text forces a line break."""
    lines = []
    for chunk in text.split("\n"):
        current = ""
        for word in chunk.split():
            trial = word if not current else current + " " + word
            if text_w(draw, trial, font) <= max_width or not current:
                current = trial
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
    return lines


def wrap_capped(draw, text, font, max_width, max_lines, what):
    """Wrap and fail loudly if the line cap is exceeded. Text is
    never truncated and never ellipsised."""
    lines = greedy_wrap(draw, text, font, max_width)
    assert len(lines) <= max_lines, (
        f"{what}: {len(lines)} lines > max {max_lines}: {lines!r}")
    return lines


def must_fit(draw, text, font, max_width, what):
    """Fail loudly if a one-liner does not fit its slot."""
    w = text_w(draw, text, font)
    assert w <= max_width, f"{what}: {w}px > {max_width}px: {text!r}"
    return text


def draw_lines(draw, x, y, lines, font, fill, leading):
    """Left-aligned lines, top-down; returns y below the last line."""
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def wrap_rich(draw, segments, max_width, max_lines, what):
    """Wrap multi-colour text. `segments` is a list of
    (text, font, fill); words keep their segment's font and colour
    across line breaks. Returns lines of (word, font, fill) tuples."""
    words = []
    for text, font, fill in segments:
        for word in text.split(" "):
            if word:
                words.append((word, font, fill))
    lines, cur, cur_w = [], [], 0
    for word, font, fill in words:
        ww = text_w(draw, word, font)
        sw = text_w(draw, " ", font) if cur else 0
        if cur and cur_w + sw + ww > max_width:
            lines.append(cur)
            cur, cur_w = [(word, font, fill)], ww
        else:
            cur.append((word, font, fill))
            cur_w += sw + ww
    if cur:
        lines.append(cur)
    assert len(lines) <= max_lines, (
        f"{what}: {len(lines)} lines > max {max_lines}: {lines!r}")
    return lines


def draw_rich(draw, x, y, lines, leading):
    """Draw wrap_rich lines; returns y below the last line."""
    for line in lines:
        xx = x
        for i, (word, font, fill) in enumerate(line):
            if i:
                xx += text_w(draw, " ", font)
            draw.text((xx, y), word, font=font, fill=fill)
            xx += text_w(draw, word, font)
        y += leading
    return y


def badge(draw, x, y, text, color, size=11, right=None):
    """Rounded status/value pill; `x` is the left edge unless `right`
    is given, in which case the pill's right edge lands on `right`."""
    font = fnt(SANS_B, size)
    tw = text_w(draw, text, font)
    pad, hgt = 7, size + 8
    if right is not None:
        x = right - (tw + pad * 2)
    draw.rounded_rectangle([x, y, x + tw + pad * 2, y + hgt],
                           radius=hgt // 2, fill=color)
    draw.text((x + pad, y + 3), text, font=font, fill=WHITE)
    return x + tw + pad * 2


def num_disc(draw, cx, cy, text, r=10, size=10):
    """Red number disc (rank-1 style) on a scene corner."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
                 outline=WHITE, width=1)
    draw.text((cx, cy), text, font=fnt(SANS_B, size), fill=WHITE,
              anchor="mm")


STATUS_COLORS = {"CONFIRMED": GREEN, "REPORTED": RED, "OFFICIAL": BLUE}


def star(draw, cx, cy, r_out, r_in, fill, outline=None):
    """Ten-point star polygon centred on (cx, cy)."""
    pts = []
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5
        r = r_out if k % 2 == 0 else r_in
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    if outline is None:
        draw.polygon(pts, fill=fill)
    else:
        draw.polygon(pts, fill=fill, outline=outline)


# =====================================================================
# SCENES -- flat-vector editorial drawings. No photos, no gore,
# no bodies, no real faces. Hero scenes are 326x72; card scenes
# are 194x38. Every element stays inside its scene box.
# =====================================================================

def paint_kyiv(draw, x, y, w, h):
    """Hero 1 scene: night Kyiv cityscape. An opera-house-like
    building with columns and lit windows, orange fire at the
    bottom right, grey drone-smoke above the roofline, a small
    blue-and-yellow flag at the bottom left."""
    draw.rectangle([x, y, x + w, y + h], fill=NAVY2)
    for sx, sy in [(x + 14, y + 6), (x + 90, y + 4), (x + 170, y + 8),
                   (x + 250, y + 6), (x + 310, y + 10)]:
        draw.ellipse([sx, sy, sx + 3, sy + 3], fill=WHITE)
    # drone smoke drifting above the roofline
    for sx, sy, sr in [(x + 240, y + 8, 9), (x + 258, y + 14, 11),
                       (x + 280, y + 8, 8), (x + 300, y + 16, 9)]:
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr],
                     fill=(110, 110, 115))
    draw.rectangle([x, y + 60, x + w, y + h], fill=(12, 18, 34))
    # opera-house-like building: wide cream block, pediment, columns
    hx, hy, hw = x + 34, y + 20, 220
    draw.rectangle([hx, hy, hx + hw, y + h], fill=(240, 228, 200))
    draw.polygon([(hx - 8, hy), (hx + hw // 2, hy - 10),
                  (hx + hw + 8, hy)], fill=(170, 70, 50))
    for i in range(6):
        cx = hx + 12 + i * 34
        draw.rectangle([cx, hy + 4, cx + 8, y + 60], fill=(200, 182, 140))
    for i in range(5):
        wx = hx + 26 + i * 40
        draw.rectangle([wx, hy + 8, wx + 14, hy + 18],
                       fill=(255, 200, 60))
    # fire bottom-right, in front of the building's right end,
    # with its own smoke plume rising above it
    fx, fy = x + w - 58, y + h - 10
    for sx, sy, sr in [(x + w - 38, y + 26, 9), (x + w - 26, y + 16, 11),
                       (x + w - 14, y + 24, 8)]:
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr],
                     fill=(110, 110, 115))
    draw.polygon([(fx, fy), (fx + 10, fy - 22), (fx + 20, fy - 8),
                  (fx + 30, fy - 24), (fx + 40, fy - 6), (fx + 50, fy)],
                 fill=ORANGE)
    draw.polygon([(fx + 14, fy), (fx + 24, fy - 14), (fx + 34, fy)],
                 fill=(255, 220, 80))
    # Ukrainian flag on a pole at the left
    draw.rectangle([x + 8, y + 44, x + 10, y + h - 2], fill=INK)
    draw.rectangle([x + 10, y + 44, x + 34, y + 52], fill=(0, 87, 183))
    draw.rectangle([x + 10, y + 52, x + 34, y + 60], fill=(255, 215, 0))


def paint_train(draw, x, y, w, h):
    """Hero 2 scene: green train crossing a flat landscape under an
    orange-gold sky, brown mountains behind, a white 'TO PYONGYANG'
    sign on a dark plate below the body, a small red star badge."""
    draw.rectangle([x, y, x + w, y + h], fill=(238, 164, 66))
    draw.ellipse([x + w - 44, y + 4, x + w - 16, y + 26],
                 fill=(255, 240, 170))
    draw.polygon([(x, y + h), (x + 70, y + 22), (x + 140, y + h)],
                 fill=(122, 82, 48))
    draw.polygon([(x + 110, y + h), (x + 180, y + 28), (x + w, y + h)],
                 fill=(96, 64, 38))
    draw.rectangle([x, y + 58, x + w, y + h], fill=(150, 110, 60))
    tx, ty, tw, th = x + 12, y + 12, w - 24, 22
    draw.rectangle([tx, ty, tx + tw, ty + th], fill=(34, 120, 60))
    draw.rectangle([tx, ty, tx + tw, ty + 5], fill=(24, 90, 44))
    for i in range(6):
        wx = tx + 14 + i * 48
        draw.rectangle([wx, ty + 8, wx + 30, ty + 18],
                       fill=(255, 220, 90))
    for wx in (tx + 16, tx + tw - 34):
        draw.ellipse([wx, ty + th, wx + 18, ty + th + 12],
                     fill=(30, 30, 30))
    # destination sign: dark plate slung below the body, white bold
    draw.rectangle([x + 104, y + 48, x + 222, y + 60], fill=NAVY)
    draw.text((x + 163, y + 49), "TO PYONGYANG",
              font=fnt(SANS_B, 9), fill=WHITE, anchor="ma")
    # small red star badge, right of the plate
    star(draw, x + 268, y + 54, 6, 2, RED)


def paint_climate(draw, x, y, w, h):
    """Hero 3 scene: dark-navy chart panel. Bars ascend 1990 -> 2026
    in teal to orange to red, a dashed white horizontal line marks
    2 C, the big white value and the gold sub-line sit top-left.
    A bar chart, not a paragraph.

    D1 fix: the "2 C" label used to sit at the line's right end,
    where the tallest (last) red bar overlaps it. It now sits in
    the clear right margin -- above the dashed line, right of the
    last bar, which ends at x+276 -- so it reads cleanly."""
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    # value starts at x+28 so the number disc in the corner
    # never covers the leading "+"
    draw.text((x + 28, y + 0), "+2.05 \u00b0C", font=fnt(SANS_B, 30),
              fill=WHITE)
    draw.text((x + 12, y + 34), "15 DAYS AT OR ABOVE 2 \u00b0C \u00b7 PRELIMINARY",
              font=fnt(SANS_B, 10), fill=GOLD)
    # dashed 2 C line, then its label in the clear right margin
    ly = y + 48
    for dx in range(x + 12, x + w - 12, 14):
        draw.line([dx, ly, dx + 8, ly], fill=WHITE, width=2)
    draw.text((x + w - 44, y + 38), "2 \u00b0C", font=fnt(SANS_B, 10),
              fill=WHITE)
    # ascending bars 1990 -> 2026, baseline y+64
    base = y + 64
    bw = 24
    cols = [TEAL, TEAL, (80, 170, 120), (200, 170, 60), (220, 140, 40),
            ORANGE, (220, 90, 40), RED, RED]
    for i in range(9):
        bh = 4 + i * 2
        bx = x + 12 + i * (bw + 6)
        draw.rectangle([bx, base - bh, bx + bw, base], fill=cols[i])
    draw.text((x + 12, y + 64), "1990", font=fnt(SANS_B, 8), fill=WHITE)
    draw.text((x + w - 34, y + 64), "2026", font=fnt(SANS_B, 8),
              fill=WHITE)


def paint_card(draw, kind, x, y, w, h):
    """Small flat scene for a story card (194x38). Every element
    stays inside the scene box."""
    if kind == "nepal":
        # Himalayan valley: grey sky, steep green slopes, a river
        # of mud and debris, a small riverside settlement, rescue
        # workers in orange vests.
        draw.rectangle([x, y, x + w, y + h], fill=(150, 160, 170))
        draw.polygon([(x, y), (x + 70, y), (x + 30, y + h), (x, y + h)],
                     fill=(60, 120, 70))
        draw.polygon([(x + w, y), (x + w - 60, y), (x + w - 26, y + h),
                      (x + w, y + h)], fill=(50, 105, 60))
        draw.polygon([(x + 62, y), (x + w - 52, y), (x + w - 70, y + h),
                      (x + 78, y + h)], fill=(150, 120, 85))
        draw.polygon([(x + 84, y + 10), (x + w - 76, y + 10),
                      (x + w - 88, y + h), (x + 96, y + h)],
                     fill=(120, 95, 65))
        # settlement: two small huts on the left bank
        draw.rectangle([x + 8, y + 22, x + 26, y + 34], fill=(200, 170, 120))
        draw.polygon([(x + 6, y + 22), (x + 17, y + 14), (x + 28, y + 22)],
                     fill=(140, 60, 40))
        draw.rectangle([x + 34, y + 24, x + 50, y + 34], fill=(210, 180, 130))
        draw.polygon([(x + 32, y + 24), (x + 42, y + 17), (x + 52, y + 24)],
                     fill=(140, 60, 40))
        # rescue workers in orange vests on the right bank
        for cx in (x + 150, x + 166, x + 182):
            draw.ellipse([cx, y + 20, cx + 4, y + 24], fill=(240, 200, 160))
            draw.rectangle([cx, y + 24, cx + 4, y + 33], fill=ORANGE)
    elif kind == "papua":
        # Night street in Jayapura, small: two burnt house frames
        # with different flames, smoke columns, deep-blue sky.
        draw.rectangle([x, y, x + w, y + h], fill=NAVY2)
        for sx, sy in [(x + 12, y + 4), (x + 90, y + 6), (x + 170, y + 4)]:
            draw.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)
        draw.rectangle([x + 52, y + 2, x + 64, y + 24], fill=(52, 62, 78))
        draw.rectangle([x + 150, y + 4, x + 160, y + 22], fill=(52, 62, 78))
        draw.rectangle([x, y + 30, x + w, y + h], fill=(12, 18, 34))
        # house 1: wide, low roof
        hx, hw = x + 10, 62
        draw.rectangle([hx, y + 20, hx + hw, y + 32], fill=(74, 48, 32))
        draw.polygon([(hx - 4, y + 20), (hx + hw // 2, y + 10),
                      (hx + hw + 4, y + 20)], fill=(52, 34, 24))
        draw.polygon([(hx + 20, y + 32), (hx + 26, y + 18), (hx + 32, y + 26),
                      (hx + 38, y + 16), (hx + 44, y + 32)], fill=ORANGE)
        # house 2: tall, narrow, steep roof
        hx, hw = x + 118, 56
        draw.rectangle([hx, y + 16, hx + hw, y + 32], fill=(74, 48, 32))
        draw.polygon([(hx - 4, y + 16), (hx + hw // 2, y + 6),
                      (hx + hw + 4, y + 16)], fill=(52, 34, 24))
        draw.polygon([(hx + 20, y + 32), (hx + 26, y + 12), (hx + 30, y + 24),
                      (hx + 34, y + 14), (hx + 38, y + 32)], fill=ORANGE)
        # distant crowd silhouettes between the houses
        for cx in range(x + 84, x + 104, 5):
            draw.ellipse([cx, y + 26, cx + 3, y + 29], fill=(8, 12, 24))
            draw.rectangle([cx, y + 29, cx + 3, y + 34], fill=(8, 12, 24))
    elif kind == "riyadh":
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
    elif kind == "church":
        # Stone church with a cross, olive trees, small crowd of
        # robed figures, pale morning sky. No violence depicted.
        draw.rectangle([x, y, x + w, y + h], fill=(200, 215, 225))
        draw.ellipse([x + 168, y + 4, x + 184, y + 16], fill=(255, 240, 170))
        # church: cream block, pitched roof, cross on top
        draw.rectangle([x + 70, y + 14, x + 130, y + h], fill=(235, 225, 200))
        draw.polygon([(x + 64, y + 14), (x + 100, y + 2),
                      (x + 136, y + 14)], fill=(180, 90, 60))
        draw.line([x + 100, y - 2, x + 100, y + 6], fill=(90, 60, 40),
                  width=2)
        draw.line([x + 95, y + 1, x + 105, y + 1], fill=(90, 60, 40),
                  width=2)
        draw.rectangle([x + 94, y + 22, x + 106, y + h], fill=(90, 60, 40))
        draw.rectangle([x + 76, y + 18, x + 84, y + 26], fill=(90, 140, 190))
        draw.rectangle([x + 116, y + 18, x + 124, y + 26],
                       fill=(90, 140, 190))
        # olive trees left and right
        for tx in (x + 24, x + 158):
            draw.rectangle([tx, y + 22, tx + 3, y + h], fill=(90, 70, 40))
            draw.ellipse([tx - 8, y + 8, tx + 12, y + 24],
                         fill=(110, 140, 80))
        # robed figures in front
        for cx in (x + 44, x + 56, x + 146):
            draw.ellipse([cx, y + 24, cx + 4, y + 28], fill=(60, 50, 40))
            draw.polygon([(cx - 2, y + 38), (cx + 2, y + 28),
                          (cx + 6, y + 38)], fill=(70, 60, 50))
    elif kind == "lebanon":
        # UN-style blue flag and document, Beirut skyline silhouette,
        # broken building outline, pale sky. No bodies.
        draw.rectangle([x, y, x + w, y + h], fill=(205, 220, 235))
        # skyline silhouette
        for bx, bh in [(120, 22), (146, 30), (172, 18)]:
            draw.rectangle([x + bx, y + h - bh, x + bx + 22, y + h],
                           fill=(120, 130, 145))
        # broken building: jagged top edge
        draw.polygon([(x + 150, y + h), (x + 150, y + 18), (x + 158, y + 10),
                      (x + 164, y + 18), (x + 172, y + 8), (x + 178, y + 16),
                      (x + 186, y + 12), (x + 186, y + h)], fill=(90, 95, 110))
        # UN flag on a pole, left
        draw.rectangle([x + 12, y + 4, x + 14, y + h], fill=(60, 60, 60))
        draw.rectangle([x + 14, y + 4, x + 52, y + 20], fill=(40, 110, 200))
        draw.ellipse([x + 28, y + 8, x + 38, y + 16], fill=WHITE)
        # document with lines, centre-left
        draw.rectangle([x + 62, y + 8, x + 108, y + 32], fill=WHITE,
                       outline=(120, 120, 120), width=1)
        for ly in (14, 20, 26):
            draw.line([x + 68, y + ly, x + 102, y + ly], fill=GREY, width=1)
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
        # scene box; it never bleeds into the headline zone)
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


HERO_PAINTERS = {"kyiv": paint_kyiv, "train": paint_train,
                 "climate": paint_climate}


# =====================================================================
# DATA -- wording is the v8 fact spec, checked against SOURCES.md.
# Nothing here is invented or re-dated.
# =====================================================================

MASTHEAD_DATE = "Thursday 3 December 2026"
MASTHEAD_DECK = ("31 stories \u2014 Ukraine counts 25 dead, Nepal declares "
                 "3,915 dead, November breaks 2 \u00b0C")
MASTHEAD_RIGHT = ("31 SOURCED STORIES \u00b7 13 DRAWN SCENES \u00b7 "
                  "18 IN BRIEF \u00b7 ALL TIMES UTC")

# (value, caption, date tag) -- white bold value on the dark navy
# band, white bold condensed caption, gold date tag. Caption 2 is
# the long one: at 11pt it measures 152px against a 146px slot, so
# the renderer steps it down to 10.5pt (145px) instead of dropping
# ", NEPAL" (D2 fix). Date tags are a required feature and are kept.
NUMBERS = [
    ("25", "KILLED ACROSS UKRAINE", "(DEC 2, BBC)"),
    ("3,915", "MISSING DECLARED DEAD, NEPAL", "(DEC 3, NDRRMA)"),
    ("+2.05 \u00b0C", "NOVEMBER OVER 2 \u00b0C", "(DEC 2, PRELIMINARY ERA5)"),
    ("224", "FEARED DEAD AT SEA", "(DEC 1, LOCAL OFFICIAL)"),
    ("20,000+", "GAZA TENTS FLOODED", "(DEC 2, MEDIA OFFICE)"),
    ("38+", "KILLED IN PAPUA", "(DEC 3, MINISTRY TOLL)"),
]

HEROES = [
    dict(num=1, scene="kyiv", pill="25 KILLED", kicker="EUROPE \u00b7 WAR",
         headline="Ukraine Counts 25 Dead",
         deck=["10 in Kyiv, 6 at Kharkiv bus station.",
               "Separate mall strike Thu: 4 killed. \u2014 BBC"],
         why=("Third straight day of daylight strikes on the capital; "
              "German embassy damaged, fire at the National Opera."),
         source="BBC \u00b7 REUTERS \u00b7 ONE TURN", status="CONFIRMED"),
    dict(num=2, scene="train", pill="FIRST IN 44 YEARS",
         kicker="EAST ASIA \u00b7 DIPLOMACY",
         headline="Kim Goes Home From China",
         deck=["Toured Tianjin, left by train.",
               "First state visit in 44 years. \u2014 Reuters"],
         why=("Both sides agreed to deepen cooperation; his wife "
              "Ri Sol-ju went with him."),
         source="REUTERS \u00b7 XINHUA", status="CONFIRMED"),
    dict(num=3, scene="climate", pill="+2.05 \u00b0C",
         kicker="GLOBAL \u00b7 CLIMATE",
         headline="First month on record\nabove 2 \u00b0C",
         deck=["November 2026, preliminary ERA5.",
               "Reported Dec 2. \u2014 Copernicus"],
         why="Preliminary data; one month is not the Paris goal.",
         source="COPERNICUS \u00b7 CNN",
         status="REPORTED \u00b7 PRELIMINARY (DEC 2)"),
]

# Cards 4-13. Headlines are TITLE CASE bold SERIF (ranks 2+3 style),
# never ALL CAPS. `why_size` is 10pt everywhere except card 5: the
# full spec WHY ("...burned in Jayapura and Paniai.") needs 7.5pt to
# fit its two-line slot (D4 fix); at 8pt it still spills "Paniai."
# onto a third line, and the wording itself must not be shortened.
CARDS = [
    dict(num=4, scene="nepal", headline="Nepal Declares 3,915 Missing Dead",
         deck=["Missing since Aug floods, declared",
               "dead Thu. Toll now 5,366. \u2014 NDRRMA"],
         why="Death certificates and compensation now; 1,370 still missing.",
         source="NDRRMA \u00b7 REUTERS \u00b7 CNN", status="CONFIRMED",
         pill="3,915 DECLARED DEAD"),
    dict(num=5, scene="papua", headline="38 Killed in Papua",
         deck=["Ministry toll, Dec 3; earlier count 17.",
               "80 hurt, 9,172 displaced. \u2014 Amnesty"],
         why=("Violence at independence-anniversary protests; homes and "
              "shops burned in Jayapura and Paniai."),
         source="MINISTRY VIA AMNESTY \u00b7 ONE TURN", status="REPORTED",
         pill="38 KILLED", why_size=7.5),
    dict(num=6, scene="boat", headline="224 Feared Dead at Sea",
         deck=["224 dead Dec 1, official says.",
               "395 aboard, 171 survived. \u2014 BBC"],
         why="Reuters 100+, AP 50+; 224 is one local official's toll.",
         source="BBC \u00b7 ONE TURN", status="REPORTED", pill="224 DEAD"),
    dict(num=7, scene="gaza", headline="Gaza Tents Flooded",
         deck=["20,000+ tents flooded (Dec 2).",
               "Storm began Wed. \u2014 Gaza media office"],
         why=("Dec-3 update: 67 sites, 4,902 families hit; "
              "a five-year-old drowned."),
         source="GAZA MEDIA OFFICE \u00b7 REUTERS", status="REPORTED",
         pill="20,000+"),
    dict(num=8, scene="church", headline="Pope Calls Church Attacks Racist",
         deck=["Spoke Wed 2 Dec; six outposts",
               "dismantled. 13 arrested. \u2014 Al Jazeera"],
         why=("Two West Bank churches, a monastery attacked; "
              "Israel acted after it."),
         source="AL JAZEERA \u00b7 ONE TURN", status="REPORTED",
         pill="RACIST ATTACKS"),
    dict(num=9, scene="lebanon", headline="UN: War Crimes in Lebanon",
         deck=["\u2018Reasonable grounds\u2019, report",
               "Tue 1 Dec. 4,000+ killed. \u2014 Reuters"],
         why=("UN rights chief told states Wed 2 Dec to act; "
              "Hezbollah also named."),
         source="REUTERS \u00b7 ONE TURN", status="REPORTED",
         pill="WAR CRIMES"),
    dict(num=10, scene="riyadh", headline="Debris Hits Riyadh Tower",
         deck=["Four hurt as missile downed.",
               "01:59, Olaya district. \u2014 Reuters"],
         why="Air defences destroyed the missile; debris hit an office tower.",
         source="REUTERS \u00b7 ONE TURN", status="CONFIRMED", pill="4 HURT"),
    dict(num=11, scene="senate", headline="Huang: Chips Were Smuggled",
         deck=["Tells Senate some chips reached China.",
               "Hearing Thu 3 Dec, 10:00. \u2014 One Turn"],
         why="Outcome, not preview: he reversed his stance on Megaspeed.",
         source="ONE TURN", status="REPORTED", pill="SMUGGLED"),
    dict(num=12, scene="space", headline="Clipper Flies Past Earth",
         deck=["20:14 UTC flyby past Earth.",
               "Gravity assist to Jupiter. \u2014 NASA JPL"],
         why=("A navigation milestone, not a discovery "
              "\u2014 no new science announced."),
         source="NASA JPL \u00b7 EARTHSKY", status="OFFICIAL",
         pill="20:14 UTC"),
    dict(num=13, scene="court", headline="Kim Keon Hee Term Upheld",
         deck=["Ex-first lady\u2019s five-year term upheld.",
               "Supreme Court, Thu 3 Dec. \u2014 Reuters"],
         why=("Ruling is final; with a separate 19 Nov term, "
              "her total is nine years."),
         source="REUTERS \u00b7 ONE TURN", status="CONFIRMED",
         pill="TERM UPHELD"),
]

# (number, kicker, body, source) -- rendered "N KICKER -- body -- source"
# in two 9pt columns, 308px each. The spec wants one line each; in
# practice only briefs 24 and 29 can reach one line without losing a
# fact, so only those two are shortened (D3 fix):
#   24: "Yen tops 160/$; US 10-yr yield >5%."          (300px, 1 line)
#   29: "Ex-general jailed 15 yrs, 2024 coup attempt." (299px, 1 line)
# The other sixteen keep their full wording. Measured with the real
# fonts, even their shortest faithful shortenings still exceed the
# 308px column -- 14: 470, 15: 376, 16: 452, 17: 454, 18: 507,
# 19: 464, 20: 337, 21: 375, 22: 458, 23: 444, 25: 447, 26: 409,
# 27: 434, 28: 434, 30: 458, 31: 464 -- so one line would require
# dropping a fact (a clause, a figure or a date), which the spec
# forbids. Fixing those needs a layout change (wider columns or a
# smaller brief font), not more wording cuts.
BRIEFS = [
    (14, "NATO", "Rubio warns war may spread; Poland proposes intercepting missiles over Ukraine.",
     "Reuters (Dec 2, Brussels)"),
    (15, "SUDAN", "UAE quits the peace Quad; UN chief: famine warnings \u2018flashing red\u2019.",
     "One Turn"),
    (16, "KENYA", "Commercial oil production begins; Turkana to Mombasa, target 20,000 barrels a day.",
     "Africanews / AFP"),
    (17, "RUSSIA CLAIM", "Moscow claims 918 Ukrainian drones downed overnight, 66 near Moscow; not independently confirmed.",
     "Reuters"),
    (18, "INDIA", "Parliament passes seats-redraw and women\u2019s reservation bills; opposition warns on maps.",
     "NPR / Japan Times / DW"),
    (19, "MLB", "Players locked out after labour talks fail; owners push salary cap, 2027 start in doubt.",
     "BBC / CNBC / CBC"),
    (20, "CALIFORNIA", "Record rain: 10+ inches, 3 dead, Dec 1\u20132; record 4.06 in at Long Beach.",
     "AP"),
    (21, "CONGO", "First Ebola vaccine trial doses in Bunia (Nov 30); 6,082 dead of 12,366 cases.",
     "RFI"),
    (22, "SPACE WEAPON", "Pentagon confirms China tested a space weapon in late October; kinetic system, no debris field.",
     "AP (Dec 2)"),
    (23, "OIL", "Prices rise a third straight session on Hormuz worries; Brent $95.53, WTI $87.16.",
     "CBS / OilPrice / The Guardian"),
    (24, "YEN", "Yen tops 160/$; US 10-yr yield >5%.",
     "Japan Times / CNBC"),
    (25, "AUSTRALIA", "Heatwave; 40 \u00b0C forecast for western Sydney (observed Thu peaks 39.3 \u00b0C).",
     "Bureau of Meteorology"),
    (26, "ICC", "Ressa ends Duterte testimony; drug-war killings began when Duterte took office in 2016.",
     "Abogado"),
    (27, "EL SALVADOR", "500+ face one mass trial over nearly 15,000 crimes, held at CECOT prison.",
     "One Turn"),
    (28, "SYRIA", "Ex-general Bassam al-Hassan extradited from Lebanon to France over 2013 chemical attacks.",
     "One Turn"),
    (29, "BOLIVIA", "Ex-general jailed 15 yrs, 2024 coup attempt.",
     "One Turn"),
    (30, "US JOBS", "Jobless claims fall to 181,000, lowest since May 1969 (week ended Nov 28).",
     "Labor Dept / Reuters"),
    (31, "US COURTS", "Supreme Court hears arguments on state AR-15 bans; justices appear divided.",
     "BBC / Al Jazeera / UPI"),
]

# DATE CHECK box: 15 items, each with its real date. Sri Lanka 355
# is Cyclone Ditwah, Nov-Dec 2025 -- not a 2026 story at all.
NOT_TEXT = (
    "NOT 3 DECEMBER \u2014 \u00d7 Buffett died Tue 1 Dec, aged 96 \u00b7 "
    "\u00d7 Epstein bill: Senate Wed 2 Dec, House 419\u20134 Tue 1 Dec \u00b7 "
    "\u00d7 Kyiv wave struck Wed 2 Dec \u2014 the mall strike Thu is separate \u00b7 "
    "\u00d7 Kim arrived Tue 1 Dec \u2014 the visit ends Thu \u00b7 "
    "\u00d7 Kim Keon Hee\u2019s 19 Nov term was a SEPARATE 4-year term; "
    "Thu 3 Dec upheld the 5-year term \u00b7 "
    "\u00d7 Fort Hood: stay granted Mon 30 Nov; 10th Circuit lifted it Wed "
    "2 Dec; Army moved the execution to Sat 5 Dec \u00b7 "
    "\u00d7 PNG Bougainville vote Wed 2 Dec, 81\u201325 against ratification \u00b7 "
    "\u00d7 Sri Lanka \u2018355 dead\u2019 is Cyclone Ditwah, Nov\u2013Dec 2025 \u2014 "
    "not 2026 \u00b7 "
    "\u00d7 Nepal flood was 26 Aug \u2014 only the declaration of the missing "
    "as dead is Thu 3 Dec \u00b7 "
    "\u00d7 California rain fell Tue 1\u20132 Dec; the toll was tallied Dec 3 \u00b7 "
    "\u00d7 Pope spoke Wed 2 Dec; the church arsons were Tue night 1 Dec \u00b7 "
    "\u00d7 Lebanon UN report published Tue 1 Dec \u00b7 "
    "\u00d7 Climate data reported Wed 2 Dec, preliminary ERA5 \u00b7 "
    "\u00d7 Mauritania boat sank Tue 1 Dec \u00b7 "
    "\u00d7 Gaza storm began Wed 2 Dec"
)

FOOTER_SOURCES = (
    "Sources: BBC, CNN, Reuters, The Guardian, AP, RFI, NASA JPL, "
    "Copernicus, EarthSky, NDRRMA, US Labor Dept, One Turn \u2014 3 Dec 2026. "
    "Drawn scenes, not photos. Original artwork."
)
FOOTER_LEGEND = (
    "CONFIRMED = 2+ outlets \u00b7 REPORTED = single outlet, aid/local tally "
    "or preliminary data \u00b7 OFFICIAL = government agency or official dataset."
)

# map pins: (story number, x, y) inside the map box; star = space,
# thermometer = global climate. Clipper (12) is the star, unpinned.
MAP_PINS = [(1, 208, 32), (2, 318, 30), (4, 288, 58), (5, 332, 96),
            (6, 150, 78), (7, 240, 64), (8, 196, 52), (9, 228, 48),
            (10, 264, 76), (11, 58, 58), (13, 340, 46)]
MAP_STAR = (140, 62)      # 12: Clipper, Atlantic flyby
MAP_THERMO = (118, 100)   # 3: climate, global

USAGE = {}


# =====================================================================
# SECTIONS
# =====================================================================

def build_masthead(draw, y):
    """Navy band, 86px: gold kicker left, counts + ALL TIMES UTC
    right, huge serif date centred, one-line deck below it."""
    height = 86
    draw.rectangle([0, y, W, y + height], fill=NAVY)
    draw.text((12, y + 7), "THE WORLD IN ONE DAY",
              font=fnt(SANS_B, 12), fill=GOLD)
    rfont = fnt(SANS_B, 10)
    draw.text((W - 12 - text_w(draw, MASTHEAD_RIGHT, rfont), y + 8),
              MASTHEAD_RIGHT, font=rfont, fill=WHITE)
    draw.text((W // 2, y + 24), MASTHEAD_DATE, font=fnt(SERIF_B, 44),
              fill=WHITE, anchor="ma")
    must_fit(draw, MASTHEAD_DECK, fnt(SANS_R, 13), W - 24, "masthead deck")
    draw.text((W // 2, y + 70), MASTHEAD_DECK, font=fnt(SANS_R, 13),
              fill=(220, 225, 235), anchor="ma")
    return y + height


def build_numbers(draw, y):
    """Dark navy band, 66px: 'THURSDAY IN NUMBERS' label at the
    left, then six centred columns: 24pt WHITE bold value, bold
    condensed white caption, bold condensed gold date tag. A caption
    that is too wide for its 146px slot steps down half a point at
    a time (D2: caption 2 lands at 10.5pt) instead of losing words."""
    height = 66
    draw.rectangle([0, y, W, y + height], fill=NAVY)
    draw.text((12, y + 20), "THURSDAY", font=fnt(SANS_B, 11), fill=GOLD)
    draw.text((12, y + 34), "IN NUMBERS", font=fnt(SANS_B, 11), fill=GOLD)
    x0, col_w = 112, 150
    slot = col_w - 4
    cap11 = fnt(SANS_CB, 11)
    for i, (value, cap1, cap2) in enumerate(NUMBERS):
        cx = x0 + i * col_w + col_w // 2
        must_fit(draw, value, fnt(SANS_B, 24), slot,
                 f"numbers value {value!r}")
        # caption steps down half a point at a time until it fits;
        # the gold date tag stays at 11pt (it always fits).
        cap_size = fit_size(draw, cap1, SANS_CB, 11, 9, slot)
        cap_font = fnt(SANS_CB, cap_size)
        must_fit(draw, cap1, cap_font, slot, f"numbers caption {cap1!r}")
        must_fit(draw, cap2, cap11, slot, f"numbers caption {cap2!r}")
        USAGE[f"caption_size_{i + 1}"] = cap_size
        draw.text((cx, y + 2), value, font=fnt(SANS_B, 24), fill=WHITE,
                  anchor="ma")
        draw.text((cx, y + 32), cap1, font=cap_font, fill=WHITE,
                  anchor="ma")
        draw.text((cx, y + 46), cap2, font=cap11, fill=GOLD,
                  anchor="ma")
    return y + height


def build_heroes(draw, y):
    """Three hero cards, 326px wide, gap 11, left 12. Scene 72px,
    kicker, title-case serif headline 22pt (max 2 lines), 2-line
    deck 13pt, WHY IT MATTERS label + why text (max 2 lines),
    source + status pill. Section height is the tallest hero."""
    col_w, gap, left = 326, 11, 12
    scene_h = 72
    head_font = fnt(SERIF, 22)
    deck_font = fnt(SANS_R, 13)
    why_font = fnt(SANS_R, 11)
    label_font = fnt(SANS_B, 11)
    kicker_font = fnt(SANS_B, 12)
    src_font = fnt(SANS_R, 11)
    heights = []
    for i, hero in enumerate(HEROES):
        x = left + i * (col_w + gap)
        HERO_PAINTERS[hero["scene"]](draw, x, y, col_w, scene_h)
        num_disc(draw, x + 14, y + 14, str(hero["num"]))
        badge(draw, 0, y + 7, hero["pill"], RED, size=11,
              right=x + col_w - 7)
        yy = y + scene_h + 5
        must_fit(draw, hero["kicker"], kicker_font, col_w, "hero kicker")
        draw.text((x, yy), hero["kicker"], font=kicker_font, fill=RED)
        yy += 15
        head = wrap_capped(draw, hero["headline"], head_font, col_w, 2,
                           "hero headline")
        yy = draw_lines(draw, x, yy, head, head_font, INK, 26)
        yy += 3
        for line in hero["deck"]:
            must_fit(draw, line, deck_font, col_w, "hero deck")
        yy = draw_lines(draw, x, yy, hero["deck"], deck_font, INK, 15)
        yy += 3
        draw.text((x, yy), "WHY IT MATTERS:", font=label_font, fill=RED)
        yy += 12
        why = wrap_capped(draw, hero["why"], why_font, col_w, 2, "hero why")
        yy = draw_lines(draw, x, yy, why, why_font, INK, 13)
        yy += 4
        status = hero["status"]
        pill_size = 10 if len(status) > 12 else 11
        pill_w = (text_w(draw, status, fnt(SANS_B, pill_size)) + 14)
        src_w = text_w(draw, hero["source"], src_font)
        assert src_w + 8 + pill_w <= col_w, (
            f"hero {hero['num']} source+status too wide: "
            f"{src_w}+{pill_w} > {col_w}")
        draw.text((x, yy), hero["source"], font=src_font, fill=GREY)
        badge(draw, 0, yy - 2, status, STATUS_COLORS[status.split(" ")[0]],
              size=pill_size, right=x + col_w)
        heights.append(yy + 12)
    USAGE["hero_height"] = max(heights) - y
    return y + max(heights) - y


def build_cards(draw, y):
    """Two rows of five cards, 196px wide, gap 5, left 12, row
    height 159, row gap 4. Scene 38px with number disc and red
    value pill; TITLE CASE bold SERIF headline 15pt max 2 lines;
    deck 10pt 2 lines; WHY 10pt max 2 lines with a bold red prefix
    (card 5's WHY is 7.5pt so the full spec wording fits);
    source 11pt condensed bold on its own line; status pill 11pt
    pinned at the bottom."""
    card_w, gap, left = 196, 5, 12
    inner = card_w - 12
    row_h, row_gap = 159, 4
    head_font = fnt(SERIF, 15)
    deck_font = fnt(SANS_R, 10)
    why_b_font = fnt(SANS_B, 10)
    src_font = fnt(SANS_CB, 11)
    max_head = 0
    for row in range(2):
        for col in range(5):
            card = CARDS[row * 5 + col]
            x = left + col * (card_w + gap)
            t = y + row * (row_h + row_gap)
            draw.rectangle([x, t, x + card_w, t + row_h], fill=WHITE,
                           outline=(200, 190, 170), width=1)
            paint_card(draw, card["scene"], x + 1, t + 1, card_w - 2, 38)
            num_disc(draw, x + 13, t + 13, str(card["num"]), r=9, size=9)
            badge(draw, 0, t + 6, card["pill"], RED, size=10,
                  right=x + card_w - 6)
            head_lines = wrap_capped(draw, card["headline"], head_font,
                                     inner, 2,
                                     f"card headline {card['headline']!r}")
            max_head = max(max_head, len(head_lines))
            draw_lines(draw, x + 6, t + 42, head_lines, head_font, INK, 17)
            for line in card["deck"]:
                must_fit(draw, line, deck_font, inner, "card deck")
            draw_lines(draw, x + 6, t + 76, card["deck"], deck_font, INK, 12)
            why_size = card.get("why_size", 10)
            why_font = fnt(SANS_R, why_size)
            why_b = fnt(SANS_B, why_size)
            why_lines = wrap_rich(
                draw, [("WHY: ", why_b, RED), (card["why"], why_font, INK)],
                inner, 2, f"card why {card['num']}")
            draw_rich(draw, x + 6, t + 100, why_lines, 11)
            src_w = text_w(draw, card["source"], src_font)
            assert src_w <= inner, (
                f"card {card['num']} source too wide: {src_w} > {inner}")
            draw.text((x + 6, t + 123), card["source"], font=src_font,
                      fill=GREY)
            badge(draw, 0, t + 139, card["status"],
                  STATUS_COLORS[card["status"]], size=11,
                  right=x + card_w - 6)
    USAGE["card_headline_lines"] = max_head
    return y + 2 * row_h + row_gap


def build_bottom(draw, y):
    """Bottom band: world map with numbered pins 1-13 on the left,
    18 briefs in TWO columns of nine on the right. Height is the
    taller of the map block and the briefs block."""
    head_font = fnt(SANS_B, 12)
    must_fit(draw, "WHERE IT HAPPENED \u2014 13 STORIES PINNED", head_font,
             380, "map header")
    draw.text((12, y), "WHERE IT HAPPENED \u2014 13 STORIES PINNED",
              font=head_font, fill=INK)
    must_fit(draw, "ALSO ON 3 DECEMBER \u2014 18 MORE", head_font, 620,
             "briefs header")
    draw.text((392, y), "ALSO ON 3 DECEMBER \u2014 18 MORE", font=head_font,
              fill=INK)
    # --- map
    mx, my, mw, mh = 12, y + 16, 360, 120
    draw.rectangle([mx, my, mx + mw, my + mh], fill=LIGHT,
                   outline=(200, 190, 170), width=1)
    for ex, ey, rx, ry in [(55, 58, 30, 26), (72, 96, 16, 10),
                           (205, 32, 22, 13), (205, 78, 20, 24),
                           (290, 48, 44, 20), (316, 100, 20, 8)]:
        draw.ellipse([mx + ex - rx, my + ey - ry, mx + ex + rx,
                      my + ey + ry], fill=BEIGE)
    pin_font = fnt(SANS_B, 10)
    for num, px, py in MAP_PINS:
        draw.ellipse([mx + px - 10, my + py - 10, mx + px + 10,
                      my + py + 10], fill=RED, outline=WHITE, width=1)
        draw.text((mx + px, my + py), str(num), font=pin_font, fill=WHITE,
                  anchor="mm")
    # star marker 12: Clipper, Atlantic flyby (1.5x)
    sx, sy = MAP_STAR
    star(draw, mx + sx, my + sy, 12, 5, GOLD, outline=WHITE)
    draw.text((mx + sx + 16, my + sy), "12", font=fnt(SANS_B, 10),
              fill=NAVY, anchor="lm")
    # thermometer marker 3: climate, global (1.5x)
    tx, ty = MAP_THERMO
    draw.rectangle([mx + tx - 3, my + ty - 18, mx + tx + 3, my + ty - 3],
                   fill=RED)
    draw.ellipse([mx + tx - 8, my + ty - 9, mx + tx + 8, my + ty + 6],
                 fill=RED, outline=WHITE, width=1)
    draw.text((mx + tx + 13, my + ty - 6), "3", font=fnt(SANS_B, 10),
              fill=RED, anchor="lm")
    leg_font = fnt(SANS_R, 10)
    leg1 = ("Red pin = featured story \u00b7 star = space \u00b7 "
            "thermometer = global")
    leg2 = ("Clipper flies past Earth \u2014 no pin: a space story, "
            "not a place.")
    must_fit(draw, leg1, leg_font, 360, "map legend 1")
    must_fit(draw, leg2, leg_font, 360, "map legend 2")
    draw.text((12, my + mh + 4), leg1, font=leg_font, fill=INK)
    draw.text((12, my + mh + 16), leg2, font=leg_font, fill=INK)
    map_end = my + mh + 28
    # --- briefs, two columns of nine
    brief_font = fnt(SANS_R, 9)
    brief_b_font = fnt(SANS_B, 9)
    col_h = []
    brief_lines = {}
    for ci in range(2):
        bx = 392 + ci * 308
        yy = y + 16
        for num, kicker, body, src in BRIEFS[ci * 9:(ci + 1) * 9]:
            lines = wrap_rich(
                draw,
                [(f"{num} {kicker} \u2014 ", brief_b_font, RED),
                 (body + " \u2014 ", brief_font, INK),
                 (src, brief_font, GREY)],
                308, 2, f"brief {num}")
            brief_lines[num] = len(lines)
            yy = draw_rich(draw, bx, yy, lines, 10)
            yy += 1
        col_h.append(yy - (y + 16))
    USAGE["brief_col_heights"] = col_h
    USAGE["brief_lines"] = brief_lines
    brief_end = y + 16 + max(col_h)
    height = max(map_end, brief_end) - y
    USAGE["bottom_height"] = height
    return y + height


def build_not(draw, y):
    """Red 2px border box. Text 10pt red bold, wrapped to fit;
    height follows the line count."""
    font = fnt(SANS_B, 10)
    lines = wrap_capped(draw, NOT_TEXT, font, 976, 8, "NOT box")
    USAGE["not_lines"] = len(lines)
    height = len(lines) * 13 + 8
    draw.rectangle([12, y, 1012, y + height], outline=RED, width=2)
    draw_lines(draw, 22, y + 4, lines, font, RED, 13)
    return y + height


def build_footer(draw, y):
    """20px: centred source line 10pt bold, legend line 9pt."""
    height = 20
    must_fit(draw, FOOTER_SOURCES, fnt(SANS_B, 10), W, "footer sources")
    must_fit(draw, FOOTER_LEGEND, fnt(SANS_R, 9), W, "footer legend")
    draw.text((W // 2, y), FOOTER_SOURCES, font=fnt(SANS_B, 10),
              fill=INK, anchor="ma")
    draw.text((W // 2, y + 11), FOOTER_LEGEND, font=fnt(SANS_R, 9),
              fill=GREY, anchor="ma")
    return y + height


def main():
    image = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(image)
    y = 0
    y = build_masthead(draw, y)            # 86
    y += 3
    y = build_numbers(draw, y)             # 66
    y += 3
    y = build_heroes(draw, y)              # tallest hero
    y += 4
    y = build_cards(draw, y)               # 322
    y += 4
    y = build_bottom(draw, y)              # taller of map / briefs
    y += 3
    y = build_not(draw, y)                 # 15-item DATE CHECK
    y += 3
    y = build_footer(draw, y)              # 20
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
