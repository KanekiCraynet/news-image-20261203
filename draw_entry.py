#!/usr/bin/env python3
"""Render entry.png for 'The World in One Day - 3 December 2026' (v6.1).

v6.1: footer bold dark ink; tail items 22pt -> 24pt and card
datelines 20pt -> 22pt, both in Noto Sans Condensed Bold (Liberation
Bold overflows their fixed slots at those sizes — see the SANS_CB
note); the +16px the tail needs is found by tightening hero
leading (36/32 -> 34/30), hero padding, the NOT box (64 -> 62),
the numbers band (114 -> 112), and the two 1px section gaps.
No wording changed anywhere.

Fresh renderer written from the prose v6 layout spec. Text only:
no scenes, no photos, no pills, no kickers, no number discs. Every
freed pixel went into type size so the page stays word-readable at
a 300px downscale.

Layout is a measured flow: each section's y is computed from the
actual wrapped heights of the text in it, with the leading the spec
fixes. No absolute y positions except the masthead top. The script
asserts instead of truncating: if any string wraps past its line
cap, or a one-liner is wider than its slot, or the footer would end
past y=1024, it raises instead of shrinking type or adding an
ellipsis. There is no ellipsis anywhere in this file.

Deterministic: no network, no randomness, no timestamps. Two runs
produce byte-identical output.

Run from the repo root:  python3 draw_entry.py  ->  entry.png
(1024x1024 RGB, under 1 MiB.)
"""

import hashlib

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

# ---- palette (v5, unchanged) ----
CREAM = (247, 242, 231)
NAVY = (11, 30, 58)
GOLD = (212, 160, 23)
RED = (192, 57, 43)
GREEN = (30, 122, 52)
BLUE = (31, 95, 168)
PURPLE = (122, 63, 160)
INK = (26, 26, 26)
GREY = (90, 90, 90)
WHITE = (255, 255, 255)
BORDER = (216, 208, 190)

# ---- fonts ----
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
# Condensed bold, used ONLY for the tail items (24pt) and card
# datelines (22pt): in Liberation Bold those sizes overflow their
# fixed slots (widest tail line 544px vs 500px column; widest
# dateline 199px vs 183px card inner width), while Noto Condensed
# Bold fits (467px / 161px) with wording and layout unchanged.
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
    """Greedy word wrap; every returned line fits max_width."""
    lines, current = [], ""
    for word in text.split():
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


# =====================================================================
# DATA — wording is the v6 brief + /tmp/v6-wording.md, checked
# against SOURCES.md. Nothing here is invented or re-dated.
# =====================================================================

MASTHEAD_DATE = "Thursday 3 December 2026"

# (value, place line, date line)
NUMBERS = [
    ("38+", "PAPUA", "DEC 3"),
    ("25", "UKRAINE", "DEC 2"),
    ("224", "AT SEA", "DEC 1"),
    ("+2.05 °C", "OVER 2 °C", "DEC 2"),
    ("20,000+", "GAZA", "DEC 2"),
    ("$95.53", "BRENT", "DEC 3"),
]

# (headline, deck)
HEROES = [
    ("38 killed in Papua",
     "REPORTED · Ministry toll Dec 3; was 17 — Amnesty"),
    ("Kim ends first state visit in 44 years",
     "CONFIRMED · Left China by train 2 Dec — Reuters"),
    ("First month on record above 2 °C",
     "REPORTED · Nov 2026, prelim. ERA5"),
]

STATUS_COLORS = {"CONFIRMED": GREEN, "REPORTED": BLUE, "PREVIEW": PURPLE}

# (status, headline, dateline)
CARDS = [
    ("CONFIRMED", "DEBRIS HITS RIYADH TOWER", "DEC 3 · REUTERS"),
    ("REPORTED", "GAZA TENTS FLOODED", "DEC 2 · GAZA"),
    ("REPORTED", "224 FEARED DEAD AT SEA", "DEC 1 · BBC"),
    ("CONFIRMED", "KIM KEON HEE TERM UPHELD", "DEC 3 · REUTERS"),
    ("REPORTED", "CLIPPER FLIES PAST EARTH", "DEC 3 · NASA"),
    ("CONFIRMED", "RUSSIA STRIKES KILL 25", "DEC 2 · BBC"),
    ("CONFIRMED", "RECORD RAIN IN CALIFORNIA", "DEC 1–2 · AP"),
    ("REPORTED", "HUANG: SOME CHIPS SMUGGLED", "DEC 3 · ONE TURN"),
    ("REPORTED", "CONGO TRIALS EBOLA VACCINE", "NOV 30 · RFI"),
    ("CONFIRMED", "CHINA TESTED SPACE WEAPON", "DEC 2 · AP"),
]

TAIL_HEADER = "31 STORIES · 10 REGIONS — 18 MORE"

# (number, text) — rendered as "N TEXT", one line each.
TAIL_ITEMS = [
    (14, "NATO — Rubio: war may spread (Dec 2)"),
    (15, "POPE — Church attacks 'racist' (Dec 2)"),
    (16, "SUDAN — UAE quits Quad; famine 'red'"),
    (17, "KENYA — Oil flows; target 20,000 a day"),
    (18, "PNG — 81–25 rejects Bougainville bid"),
    (19, "RUSSIA — Claims 918 downed Dec 3"),
    (20, "INDIA — Passes redraw, women's quota"),
    (21, "MLB — Players locked out; 2027 at risk"),
    (22, "FORT HOOD — Execution set for Sat 5 Dec"),
    (23, "OIL — Brent $95.53 amid Hormuz fears"),
    (24, "YEN — Yen past 160; US yield over 5%"),
    (25, "KYIV MALL — Strike kills 4 (Dec 3)"),
    (26, "AUSTRALIA — 40 °C forecast for Sydney"),
    (27, "ICC — Ressa ends testimony; Day 4"),
    (28, "EL SALVADOR — 500+ tried; 15,000 crimes"),
    (29, "SYRIA — Ex-general extradited (2013)"),
    (30, "BOLIVIA — Jailed 15 years over 2024 coup"),
    (31, "LEBANON — UN: war crimes grounds, Dec 1"),
]

NOT_TEXT = (
    "DATE CHECK — NOT 3 DECEMBER — Buffett died Tue 1 Dec · "
    "Epstein bill: Senate Wed 2 Dec, House 419-4 Tue 1 Dec · "
    "Kyiv struck Wed 2 Dec · Kim arrived Tue 1 Dec"
)

FOOTER_TEXT = (
    "Sources: BBC, Reuters, Guardian, AP, RFI, NASA, Copernicus, "
    "One Turn — 3 Dec 2026"
)

# Max lines actually used per zone, for the QA report.
USAGE = {}


# =====================================================================
# SECTIONS — each takes the current y, draws, and returns the y
# below it. No gaps between sections: the section heights sum to
# exactly 1024 (68 + 112 + 134 + 318 + 300 + 62 + 30).
# =====================================================================

def section_masthead(draw, y):
    """Navy band, 68px. Date only, centred, 60pt."""
    one_line(draw, MASTHEAD_DATE, font(SERIF_B, 60), W, "masthead date")
    draw.rectangle([0, y, W, y + 68], fill=NAVY)
    draw.text((W // 2, y + 34), MASTHEAD_DATE,
              font=font(SERIF_B, 60), fill=WHITE, anchor="mm")
    return y + 68


def section_numbers(draw, y):
    """Navy band, 112px. Six centred columns: 34pt value, then two
    26pt gold label lines (place, date). No header.
    (v6.1: 114 -> 112 to fund the tail bump; date glyphs end ~107px.)"""
    height = 112
    draw.rectangle([0, y, W, y + height], fill=NAVY)
    col_w = W / 6
    for i, (value, place, date) in enumerate(NUMBERS):
        cx = int((i + 0.5) * col_w)
        one_line(draw, value, font(SANS_B, 34), int(col_w) - 4,
                 f"numbers value {value!r}")
        one_line(draw, place, font(SANS_B, 26), int(col_w) - 4,
                 f"numbers label {place!r}")
        one_line(draw, date, font(SANS_B, 26), int(col_w) - 4,
                 f"numbers label {date!r}")
        draw.text((cx, y + 5), value, font=font(SANS_B, 34),
                  fill=WHITE, anchor="ma")
        draw.text((cx, y + 45), place, font=font(SANS_B, 26),
                  fill=GOLD, anchor="ma")
        draw.text((cx, y + 77), date, font=font(SANS_B, 26),
                  fill=GOLD, anchor="ma")
    return y + height


def section_heroes(draw, y):
    """Three text-only columns, 326px wide, gap 11, left 12.
    Headline 30pt serif, max 2 lines, leading 34; deck 26pt bold,
    max 2 lines, leading 30. Row height is the tallest column.
    (v6.1: leading tightened from 36/32 to fund the tail bump.)"""
    col_w, gap, left = 326, 11, 12
    head_fnt = font(SERIF, 30)
    deck_fnt = font(SANS_B, 26)
    wrapped_heroes = []
    max_lines_used = 0
    for headline, deck in HEROES:
        head = wrapped(draw, headline, head_fnt, col_w, 2, "hero headline")
        deck_lines = wrapped(draw, deck, deck_fnt, col_w, 2, "hero deck")
        wrapped_heroes.append((head, deck_lines))
        max_lines_used = max(max_lines_used, len(head) + len(deck_lines))
    # Tallest column: 2 headline lines + 4px gap + 2 deck lines.
    row_h = 2 * 34 + 4 + 2 * 30
    top = y + 1
    for i, (head, deck_lines) in enumerate(wrapped_heroes):
        x = left + i * (col_w + gap)
        yy = stack(draw, x, top, head, head_fnt, INK, 34)
        stack(draw, x, yy + 4, deck_lines, deck_fnt, INK, 30)
    USAGE["hero_lines"] = max_lines_used
    return y + 1 + row_h + 1


def section_cards(draw, y):
    """Two rows of five cards, 195px wide, gap 6, left 12, row
    height 158, row gap 2. White bg, 1px border, 6px status top
    bar. Status word 24pt, headline 24pt max 3 lines leading 30,
    dateline 22pt condensed bold one line, pinned near the card
    bottom so rows align whatever the headline length.
    (v6.1: dateline 20pt -> 22pt; condensed bold so the widest
    dateline fits the 183px inner width.)"""
    card_w, gap, left = 195, 6, 12
    inner = card_w - 12
    row_h, row_gap = 158, 2
    status_fnt = font(SANS_B, 24)
    head_fnt = font(SANS_B, 24)
    date_fnt = font(SANS_CB, 22)
    max_head_lines = 0
    for row in range(2):
        for col in range(5):
            status, headline, dateline = CARDS[row * 5 + col]
            x = left + col * (card_w + gap)
            t = y + row * (row_h + row_gap)
            head = wrapped(draw, headline, head_fnt, inner, 3,
                           f"card headline {headline!r}")
            max_head_lines = max(max_head_lines, len(head))
            one_line(draw, status, status_fnt, inner, "card status")
            one_line(draw, dateline, date_fnt, inner,
                     f"card dateline {dateline!r}")
            draw.rectangle([x, t, x + card_w, t + row_h],
                           fill=WHITE, outline=BORDER, width=1)
            draw.rectangle([x, t, x + card_w, t + 6],
                           fill=STATUS_COLORS[status])
            draw.text((x + 6, t + 10), status, font=status_fnt,
                      fill=STATUS_COLORS[status])
            stack(draw, x + 6, t + 40, head, head_fnt, INK, 30)
            draw.text((x + 6, t + 134), dateline, font=date_fnt, fill=INK)
    USAGE["card_headline_lines"] = max_head_lines
    return y + 2 * row_h + row_gap


def section_tail(draw, y):
    """Header 26pt one line, then 18 items in two columns of nine,
    24pt condensed bold one line each, leading 30. Column x: 12 and
    512, width 500. (v6.1: items 22pt -> 24pt; condensed bold so the
    widest line fits 500px; leading 28 -> 30.)"""
    height = 300
    one_line(draw, TAIL_HEADER, font(SANS_B, 26), 1000, "tail header")
    draw.text((12, y), TAIL_HEADER, font=font(SANS_B, 26), fill=INK)
    item_fnt = font(SANS_CB, 24)
    for col_i in range(2):
        x = 12 if col_i == 0 else 512
        yy = y + 30
        for number, text in TAIL_ITEMS[col_i * 9:(col_i + 1) * 9]:
            line = f"{number} {text}"
            one_line(draw, line, item_fnt, 500, f"tail item {number}")
            draw.text((x, yy), line, font=item_fnt, fill=INK)
            yy += 30
    return y + height


def section_not(draw, y):
    """Red 2px border box, 62px. Text 24pt red, max 2 lines, 980 wide.
    (v6.1: 64 -> 62 to fund the tail bump; text ends ~60px in.)"""
    height = 62
    lines = wrapped(draw, NOT_TEXT, font(SANS_B, 24), 980, 2, "NOT box")
    USAGE["not_lines"] = len(lines)
    draw.rectangle([12, y, 1012, y + height], outline=RED, width=2)
    stack(draw, 22, y + 2, lines, font(SANS_B, 24), RED, 30)
    return y + height


def section_footer(draw, y):
    """30px. One centred line, 24pt bold, dark ink."""
    height = 30
    one_line(draw, FOOTER_TEXT, font(SANS_B, 24), W, "footer")
    draw.text((W // 2, y + height // 2), FOOTER_TEXT,
              font=font(SANS_B, 24), fill=INK, anchor="mm")
    return y + height


def main():
    image = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(image)
    y = 0
    y = section_masthead(draw, y)          # 68
    y = section_numbers(draw, y)           # 112
    y = section_heroes(draw, y)            # 134
    y = section_cards(draw, y)             # 318
    y = section_tail(draw, y)              # 300
    y = section_not(draw, y)               # 62
    y = section_footer(draw, y)            # 30
    assert y <= H, f"layout overflow: footer ends at y={y}, page is {H}"
    assert len(HEROES) + len(CARDS) + len(TAIL_ITEMS) == 31, \
        "story count is not 31"
    image.save("entry.png")
    blob = open("entry.png", "rb").read()
    print(f"entry.png {len(blob)} bytes "
          f"sha256={hashlib.sha256(blob).hexdigest()} "
          f"footer_end_y={y} usage={USAGE}")


if __name__ == "__main__":
    main()
