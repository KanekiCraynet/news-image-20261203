#!/usr/bin/env python3
"""Render entry.png for 'The World in One Day - 3 December 2026' (v5).

Fresh renderer written from the prose v5 design spec. Flat drawn
illustrations only, no photos, no network, no randomness, no
timestamps: two runs produce byte-identical output.

Run from the repo root:  python3 draw_entry.py  ->  entry.png
(1024x1024 RGB, under 1 MiB.)

Design notes (v5 final): the world map and the one-line timeline are
gone, card scenes are gone, and every freed pixel went into type
size. Hero 1 is Papua (ministry toll Dec 3), promoted over Kyiv:
the Kyiv night scene is gone and Kyiv is card 9. Hero 1's WHY line
runs to three lines at 16pt; the flow layout absorbs it because its
headline is a single line, so no zone moves. All hero wording lives
in HEROES at the top of this file and every hero scene is its own
function (SCENES), so a swap is a one-line data change plus a
scene-key change.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

# ---- palette (v4, unchanged) ----
CREAM = (247, 242, 231)
NAVY = (11, 30, 58)
NIGHT = (8, 20, 40)
GOLD = (212, 160, 23)
RED = (192, 57, 43)
GREEN = (30, 122, 52)
BLUE = (31, 95, 168)
PURPLE = (122, 63, 160)
INK = (26, 26, 26)
GREY = (90, 90, 90)
WHITE = (255, 255, 255)
BORDER = (216, 208, 190)
CARD_BG = (255, 255, 255)
TEAL = (42, 157, 143)
ORANGE = (230, 126, 34)
FLAME = (233, 116, 30)
YELLOW = (245, 197, 24)

# ---- fonts ----
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"

_font_cache = {}


def get_font(path, size):
    """Cached truetype loader; key is (path, size)."""
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def text_width(draw, text, font):
    return draw.textbbox((0, 0), text, font=font)[2]


def wrap_text(draw, text, font, max_width):
    """Greedy word wrap; every returned line fits max_width.

    A single word wider than max_width still goes on its own line
    rather than being dropped.
    """
    lines, current = [], ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if text_width(draw, trial, font) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def cap_lines(draw, text, font, max_width, max_lines):
    """Wrap, then cap at max_lines, ellipsising the last line."""
    lines = wrap_text(draw, text, font, max_width)
    if len(lines) <= max_lines:
        return lines
    lines = lines[:max_lines]
    while lines and text_width(draw, lines[-1] + " …", font) > max_width:
        lines[-1] = lines[-1].rsplit(" ", 1)[0] if " " in lines[-1] else ""
    lines[-1] = (lines[-1] + " …").strip()
    return lines


def draw_wrapped(draw, x, y, lines, font, fill, leading):
    """Draw stacked left-aligned lines; return the y below the last."""
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def fit_one_line(draw, text, font, max_width):
    """Truncate one line with an ellipsis until it fits max_width."""
    if text_width(draw, text, font) <= max_width:
        return text
    while text and text_width(draw, text + " …", font) > max_width:
        text = text.rsplit(" ", 1)[0] if " " in text else text[:-1]
    return text + " …"


def draw_pill(draw, text, color, y, x=None, right=None, size=12):
    """Rounded status pill. Give x (left edge) or right (right edge)."""
    font = get_font(SANS_B, size)
    tw = text_width(draw, text, font)
    pad, height = 9, size + 8
    width = tw + pad * 2
    if right is not None:
        x = right - width
    draw.rounded_rectangle([x, y, x + width, y + height],
                           radius=height // 2, fill=color)
    draw.text((x + width // 2, y + height // 2 + 1), text,
              font=font, fill=WHITE, anchor="mm")
    return x + width


def draw_number_disc(draw, cx, cy, number, diameter=19):
    """Red disc with a white story number, centred on (cx, cy)."""
    r = diameter // 2
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    font = get_font(SANS_B, 12)
    draw.text((cx, cy + 1), str(number), font=font, fill=WHITE, anchor="mm")


# =====================================================================
# DATA — everything editable lives here, at the top of the file.
# =====================================================================

MASTHEAD_DATE = "Thursday 3 December 2026"
SUBTITLE_TAIL = "38 killed in Papua, Kim heads home, November breaks 2 °C"

NUMBERS = [
    ("38+", "KILLED IN PAPUA", "(DEC 3)"),
    ("25", "KILLED IN UKRAINE", "(DEC 2)"),
    ("224", "FEARED DEAD AT SEA", "(DEC 1)"),
    ("+2.05 °C", "NOVEMBER OVER 2 °C", "(DEC 2, PRELIM.)"),
    ("20,000+", "GAZA TENTS FLOODED", "(DEC 2)"),
    ("$95.53", "BRENT CRUDE PER BARREL", "(DEC 3, 0205 GMT)"),
]

HEROES = [
    {
        "scene": "papua",
        "pills": [("38 KILLED", RED, "left"), ("REPORTED", BLUE, "right")],
        "kicker": "ASIA · UNREST",
        "headline": "38 killed in Papua",
        "deck": "Ministry toll, Dec 3; earlier count 17.",
        "source": "MINISTRY VIA AMNESTY · ONE TURN",
        "source_short": "MINISTRY VIA AMNESTY",
        "why": "WHY IT MATTERS — Violence at independence-anniversary protests; 9,172 displaced.",
    },
    {
        "scene": "train",
        "pills": [("FIRST IN 44 YEARS", RED, "left"),
                  ("CONFIRMED", GREEN, "right")],
        "kicker": "EAST ASIA · DIPLOMACY",
        "headline": "Kim goes home from China",
        "deck": "Kim toured Tianjin, left by train. — Reuters",
        "why": "WHY IT MATTERS — Historic first in 44 years.",
    },
    {
        "scene": "climate",
        "pills": [("REPORTED · DEC 2", BLUE, "right")],
        "kicker": "GLOBAL · CLIMATE",
        "headline": "First month on record above 2 °C",
        "deck": "November 2026, preliminary ERA5. — Copernicus",
        "why": "WHY IT MATTERS — Preliminary data; one month is not the Paris goal.",
    },
]

STATUS_COLORS = {"CONFIRMED": GREEN, "REPORTED": BLUE, "PREVIEW": PURPLE}

CARDS = [
    (4, "DEBRIS HITS RIYADH TOWER", "Four hurt as missile downed.",
     "REUTERS · ONE TURN", "CONFIRMED"),
    (5, "GAZA TENTS FLOODED", "20,000+ tents flooded (Dec 2).",
     "GAZA MEDIA OFFICE · REUTERS", "REPORTED"),
    (6, "224 FEARED DEAD AT SEA", "224 dead Dec 1, official says.",
     "BBC · ONE TURN", "REPORTED"),
    (7, "KIM KEON HEE TERM UPHELD", "Ex-first lady term upheld.",
     "REUTERS · ONE TURN", "CONFIRMED"),
    (8, "CLIPPER FLIES PAST EARTH", "20:14 UTC flyby past Earth.",
     "NASA JPL · EARTHSKY", "REPORTED"),
    (9, "Russia strikes kill 25", "Strikes Wed 2 Dec; six at bus station.",
     "BBC · ONE TURN", "CONFIRMED"),
    (10, "RECORD RAIN IN CALIFORNIA", "10+ inches; 3 dead, Dec 1–2.",
     "AP · ONE TURN", "CONFIRMED"),
    (11, "HUANG: CHIPS WERE SMUGGLED", "Tells Senate some chips reached China.",
     "ONE TURN", "REPORTED"),
    (12, "CONGO TRIALS EBOLA VACCINE", "First doses in Bunia (Nov 30).",
     "RFI · ONE TURN", "REPORTED"),
    (13, "CHINA TESTED SPACE WEAPON", "Pentagon confirms Oct test.",
     "AP · ONE TURN", "CONFIRMED"),
]

# Tail wording is the final fact-checked wording (Dec 4). The old
# Court/AR-15 item is dropped, replaced by the Russia drones item.
TAIL_ITEMS = [
    (14, "NATO — Rubio: war may spread (Dec 2)"),
    (15, "POPE — Church attacks 'racist' (Dec 2)"),
    (16, "SUDAN — UAE quits Quad; famine 'red'"),
    (17, "KENYA — Oil flows; target 20,000 a day"),
    (18, "PNG — 81–25 rejects Bougainville bid"),
    (19, "RUSSIA — Claims 918 drones downed"),
    (20, "INDIA — Passes redraw, women's quota"),
    (21, "MLB — Players locked out; 2027 at risk"),
    (22, "FORT HOOD — Execution set for Sat 5 Dec"),
    (23, "OIL — Brent $95.53 amid Hormuz fears"),
    (24, "YEN — Yen past 160; US yield over 5%"),
    (25, "KYIV MALL — Strike kills 4 (Dec 3)"),
    (26, "AUSTRALIA — 40 °C forecast for Sydney"),
    (27, "ICC — Ressa ends testimony; Day 4"),
    (28, "EL SALVADOR — 500+ accused; 15,000 crimes"),
    (29, "SYRIA — Ex-general extradited (2013)"),
    (30, "BOLIVIA — Jailed 15 years over 2024 coup"),
    (31, "LEBANON — UN: war crimes, grounds (Dec 1)"),
]

NOT_TEXT = (
    "DATE CHECK — NOT 3 DECEMBER — Buffett died Tue 1 Dec · "
    "Epstein bill: Senate Wed 2 Dec, House 419-4 Tue 1 Dec · "
    "Kyiv was struck Wed 2 Dec — today, Kyiv counts the dead · "
    "Kim arrived Mon 1 Dec — the visit ends today"
)

FOOTER_TEXT = (
    "Sources: BBC, CNN, Reuters, The Guardian, AP, RFI, NASA JPL, "
    "Copernicus, EarthSky, One Turn — 3 Dec 2026. "
    "Drawn scenes, not photos. Original artwork."
)


# =====================================================================
# HERO SCENES — one function per scene, all flat drawn shapes.
# Each draws inside (x, y, w, h) and nothing outside it.
# =====================================================================

def _star_points(cx, cy, outer, inner):
    """Five-point star polygon points, deterministic."""
    import math
    pts = []
    for i in range(10):
        r = outer if i % 2 == 0 else inner
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def scene_papua(draw, x, y, w, h):
    """Papua at orange dusk: three dark-brown houses with pitched
    roofs in a row, small yellow flames above and behind them."""
    draw.rectangle([x, y, x + w, y + h], fill=(226, 122, 40))
    draw.rectangle([x, y, x + w, y + 12], fill=(238, 150, 70))
    draw.rectangle([x, y + h - 8, x + w, y + h], fill=(70, 42, 26))
    # Low sun disc, upper left.
    draw.ellipse([x + 22, y + 8, x + 48, y + 34], fill=(250, 214, 140))
    houses = [(x + 28, 66, True), (x + 128, 80, False), (x + 238, 60, True)]
    for hx, hw, on_fire in houses:
        hy = y + h - 8
        # Pitched roof, then dark-brown walls, door, one lit window.
        draw.polygon([(hx - 6, hy - 22), (hx + hw // 2, hy - 40),
                      (hx + hw + 6, hy - 22)], fill=(58, 36, 16))
        draw.rectangle([hx, hy - 22, hx + hw, hy], fill=(93, 58, 26))
        draw.rectangle([hx + hw // 2 - 5, hy - 12, hx + hw // 2 + 5, hy],
                       fill=(40, 26, 12))
        draw.rectangle([hx + 8, hy - 18, hx + 18, hy - 9], fill=YELLOW)
        if on_fire:
            # Small yellow flame rising above/behind the roof.
            fx = hx + hw - 16
            draw.polygon([(fx, hy - 34), (fx + 7, hy - 52), (fx + 14, hy - 34)],
                         fill=FLAME)
            draw.polygon([(fx + 3, hy - 34), (fx + 7, hy - 46), (fx + 11, hy - 34)],
                         fill=YELLOW)


def scene_train(draw, x, y, w, h):
    """Green train to Pyongyang under an orange sky and brown hills."""
    draw.rectangle([x, y, x + w, y + h], fill=ORANGE)
    draw.rectangle([x, y, x + w, y + 14], fill=(233, 150, 60))
    # Mountains behind the train.
    draw.polygon([(x + 6, y + 44), (x + 70, y + 12), (x + 134, y + 44)],
                 fill=(123, 74, 43))
    draw.polygon([(x + 110, y + 44), (x + 190, y + 16), (x + 270, y + 44)],
                 fill=(141, 90, 43))
    draw.polygon([(x + 230, y + 44), (x + 282, y + 20), (x + w - 4, y + 44)],
                 fill=(123, 74, 43))
    # Ground.
    draw.rectangle([x, y + h - 10, x + w, y + h], fill=(93, 58, 26))
    # Train body, roof, windows, white destination sign.
    tx, ty, tw, th = x + 18, y + 30, 250, 32
    draw.rectangle([tx, ty, tx + tw, ty + th], fill=(30, 122, 52))
    draw.rectangle([tx, ty, tx + tw, ty + 5], fill=(22, 92, 40))
    for i in range(4):
        wx = tx + 12 + i * 34
        draw.rectangle([wx, ty + 10, wx + 20, ty + 24], fill=YELLOW)
    draw.rectangle([tx + 148, ty + 9, tx + 244, ty + 25], fill=WHITE)
    sign = get_font(SANS_B, 10)
    draw.text((tx + 196, ty + 17), "TO PYONGYANG", font=sign,
              fill=NAVY, anchor="mm")
    # Wheels.
    for wx in (tx + 30, tx + 90, tx + 150, tx + 220):
        draw.ellipse([wx - 6, ty + th - 2, wx + 6, ty + th + 8],
                     fill=(40, 40, 40))
    # Red star badge, top-right.
    bx, by = x + w - 20, y + 16
    draw.ellipse([bx - 12, by - 12, bx + 12, by + 12], fill=RED)
    draw.polygon(_star_points(bx, by, 9, 4), fill=WHITE)


def scene_climate(draw, x, y, w, h):
    """November warming: big +2.05 C, gold sub, dashed 2 C line, bars."""
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    big = get_font(SANS_B, 44)
    draw.text((x + 10, y + 2), "+2.05 °C", font=big, fill=WHITE)
    sub = get_font(SANS_B, 13)
    draw.text((x + 10, y + 50), "15 DAYS AT OR ABOVE 2 °C · PRELIMINARY",
              font=sub, fill=GOLD)
    small = get_font(SANS_R, 11)
    draw.text((x + 288, y + 49), "2 °C", font=small, fill=WHITE)
    # Dashed white 2 C line above the bars.
    ly = y + 63
    for dx in range(42, 280, 13):
        draw.line([x + dx, ly, x + min(dx + 8, 280), ly], fill=WHITE, width=1)
    # Nine ascending bars, 1990 -> 2026, teal to red.
    heights = [3, 4, 5, 6, 7, 8, 9, 10, 11]
    for i, bh in enumerate(heights):
        t = i / 8
        col = (round(TEAL[0] + (RED[0] - TEAL[0]) * t),
               round(TEAL[1] + (RED[1] - TEAL[1]) * t),
               round(TEAL[2] + (RED[2] - TEAL[2]) * t))
        bx = x + 42 + i * 27
        draw.rectangle([bx, y + 75 - bh, bx + 18, y + 75], fill=col)
    yr = get_font(SANS_R, 12)
    draw.text((x + 8, y + 63), "1990", font=yr, fill=WHITE)
    draw.text((x + 292, y + 63), "2026", font=yr, fill=WHITE)


SCENES = {"papua": scene_papua, "train": scene_train,
          "climate": scene_climate}


# =====================================================================
# PAGE SECTIONS
# =====================================================================

def draw_masthead(draw):
    draw.rectangle([0, 0, W, 78], fill=NAVY)
    draw.text((12, 4), "THE WORLD IN ONE DAY",
              font=get_font(SANS_B, 14), fill=GOLD)
    right = get_font(SANS_B, 12)
    draw.text((1012, 5), "DRAWN SCENES, NOT PHOTOS",
              font=right, fill=WHITE, anchor="ra")
    draw.text((W // 2, 44), MASTHEAD_DATE,
              font=get_font(SERIF_B, 60), fill=WHITE, anchor="mm")


def draw_subtitle(draw, total):
    text = (f"{total} stories · 10 regions — {SUBTITLE_TAIL}")
    draw.text((12, 82), text, font=get_font(SANS_B, 16), fill=INK)


def draw_numbers(draw):
    draw.rectangle([0, 106, W, 196], fill=NAVY)
    draw.text((12, 107), "THURSDAY IN NUMBERS",
              font=get_font(SANS_B, 13), fill=GOLD)
    col_w = W / 6
    for i, (value, label, tag) in enumerate(NUMBERS):
        cx = int((i + 0.5) * col_w)
        draw.text((cx, 122), value, font=get_font(SANS_B, 32),
                  fill=WHITE, anchor="ma")
        label_lines = wrap_text(draw, label, get_font(SANS_B, 13), int(col_w) - 6)
        ly = 157
        for line in label_lines:
            draw.text((cx, ly), line, font=get_font(SANS_B, 13),
                      fill=GOLD, anchor="ma")
            ly += 13
        draw.text((cx, 185), tag, font=get_font(SANS_R, 11),
                  fill=GOLD, anchor="ma")


def draw_heroes(draw):
    col_w, gap, left, top, scene_h = 326, 11, 12, 200, 76
    for i, hero in enumerate(HEROES):
        x = left + i * (col_w + gap)
        SCENES[hero["scene"]](draw, x, top, col_w, scene_h)
        for text, color, side in hero["pills"]:
            if side == "left":
                draw_pill(draw, text, color, top + 4, x=x + 4)
            else:
                draw_pill(draw, text, color, top + 4, right=x + col_w - 4)
        y = top + scene_h + 5
        draw.text((x, y), hero["kicker"], font=get_font(SANS_B, 14), fill=RED)
        y += 16
        head = cap_lines(draw, hero["headline"],
                         get_font(SERIF, 30), col_w, 2)
        y = draw_wrapped(draw, x, y, head, get_font(SERIF, 30), INK, 31)
        y += 2
        # Deck carries its source inline. When a hero has a separate
        # source, use the full form only if it still fits in two
        # lines; otherwise fall back to the short form.
        deck_text = hero["deck"]
        if "source" in hero:
            full = f"{hero['deck']} — {hero['source']}"
            if len(wrap_text(draw, full, get_font(SANS_B, 16), col_w)) <= 2:
                deck_text = full
            else:
                deck_text = f"{hero['deck']} — {hero['source_short']}"
        deck = cap_lines(draw, deck_text,
                         get_font(SANS_B, 16), col_w, 2)
        y = draw_wrapped(draw, x, y, deck, get_font(SANS_B, 16), INK, 18)
        y += 2
        # WHY is capped at three lines: hero 1's fact-checked WHY
        # needs three at 16pt, and its one-line headline leaves room.
        why = cap_lines(draw, hero["why"],
                        get_font(SANS_B, 16), col_w, 3)
        draw_wrapped(draw, x, y, why, get_font(SANS_B, 16), INK, 18)


def draw_cards(draw):
    card_w, gap, left = 192, 9, 14
    row_h, row_gap = 154, 2
    top0 = 446
    for idx, (num, headline, deck, source, status) in enumerate(CARDS):
        row, col = divmod(idx, 5)
        x = left + col * (card_w + gap)
        t = top0 + row * (row_h + row_gap)
        draw.rectangle([x, t, x + card_w, t + row_h],
                       fill=CARD_BG, outline=BORDER, width=1)
        draw.rectangle([x, t, x + card_w, t + 6],
                       fill=STATUS_COLORS[status])
        draw_number_disc(draw, x + 19, t + 19, num)
        draw_pill(draw, status, STATUS_COLORS[status], t + 9,
                  right=x + card_w - 8)
        inner = card_w - 12
        y = t + 31
        head = cap_lines(draw, headline, get_font(SANS_B, 24), inner, 3)
        y = draw_wrapped(draw, x + 6, y, head, get_font(SANS_B, 24), INK, 23)
        y += 2
        deck_lines = cap_lines(draw, deck, get_font(SANS_B, 16), inner, 2)
        y = draw_wrapped(draw, x + 6, y, deck_lines,
                         get_font(SANS_B, 16), INK, 18)
        y += 2
        src = fit_one_line(draw, source, get_font(SANS_R, 11), inner)
        draw.text((x + 6, y), src, font=get_font(SANS_R, 11), fill=GREY)


def draw_tail(draw):
    n = len(TAIL_ITEMS)
    draw.text((14, 760), f"ALSO ON 3 DECEMBER — {n} MORE",
              font=get_font(SANS_B, 18), fill=INK)
    half = (n + 1) // 2
    for col_i, chunk in enumerate((TAIL_ITEMS[:half], TAIL_ITEMS[half:])):
        x = 14 if col_i == 0 else 520
        y = 782
        for num, text in chunk:
            line = fit_one_line(draw, f"{num} {text}",
                                get_font(SANS_B, 20), 490)
            draw.text((x, y), line, font=get_font(SANS_B, 20), fill=INK)
            y += 21


def draw_not_box(draw):
    draw.rectangle([12, 972, 1012, 1012], outline=RED, width=2)
    lines = wrap_text(draw, NOT_TEXT, get_font(SANS_B, 16), 980)
    draw_wrapped(draw, 22, 975, lines, get_font(SANS_B, 16), RED, 18)


def draw_footer(draw):
    draw.text((W // 2, 1021), FOOTER_TEXT,
              font=get_font(SANS_R, 11), fill=GREY, anchor="ms")


def main():
    image = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(image)
    total = len(HEROES) + len(CARDS) + len(TAIL_ITEMS)
    draw_masthead(draw)
    draw_subtitle(draw, total)
    draw_numbers(draw)
    draw_heroes(draw)
    draw_cards(draw)
    draw_tail(draw)
    draw_not_box(draw)
    draw_footer(draw)
    image.save("entry.png")


if __name__ == "__main__":
    main()
