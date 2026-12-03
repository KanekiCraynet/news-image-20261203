#!/usr/bin/env python3
"""Render entry.png for 'The World in One Day - 3 December 2026' (v4).

Fresh renderer written from the prose v4 design spec. Flat drawn
illustrations only, no photos, no network, deterministic output.
Run from the repo root:  python3 draw_entry.py  ->  entry.png
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (247, 242, 231)
NAVY = (11, 30, 58)
GOLD = (212, 160, 23)
RED = (192, 57, 43)
GREEN = (30, 122, 52)
BLUE = (31, 95, 168)
PURPLE = (122, 63, 160)
INK = (26, 26, 26)
WHITE = (255, 255, 255)
LIGHT = (239, 231, 211)
BEIGE = (216, 200, 155)
GREY = (90, 90, 90)
TEAL = (42, 157, 143)
ORANGE = (230, 126, 34)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"

_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def text_w(draw, text, fnt):
    return draw.textbbox((0, 0), text, font=fnt)[2]


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines, each fitting max_w."""
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, lh, align="left", width=None):
    for line in lines:
        if align == "center":
            draw.text((x + width // 2, y), line, font=fnt, fill=fill, anchor="ma")
        else:
            draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def pill(draw, x, y, text, color, size=12, right=None):
    """Rounded status pill; x is left edge unless right edge given."""
    fnt = font(SANS_B, size)
    tw = text_w(draw, text, fnt)
    pad, hgt = 9, size + 8
    if right is not None:
        x = right - (tw + pad * 2)
    draw.rounded_rectangle([x, y, x + tw + pad * 2, y + hgt],
                           radius=hgt // 2, fill=color)
    draw.text((x + pad, y + 3), text, font=fnt, fill=WHITE)
    return x + tw + pad * 2


def badge(draw, cx, cy, text, size=12):
    r = 12
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    fnt = font(SANS_B, size)
    draw.text((cx, cy), text, font=fnt, fill=WHITE, anchor="mm")


# ---------------------------------------------------------------- scenes
def scene_kyiv(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(16, 34, 64))
    for sx, sy in [(x + 20, y + 18), (x + 260, y + 10), (x + 150, y + 26)]:
        draw.ellipse([sx, sy, sx + 3, sy + 3], fill=WHITE)
    # opera house: cream block, pediment, columns, lit windows
    hx, hy, hw, hh = x + 55, y + 42, 190, h - 42
    draw.rectangle([hx, hy, hx + hw, y + h], fill=(240, 228, 200))
    draw.polygon([(hx - 8, hy), (hx + hw // 2, hy - 22), (hx + hw + 8, hy)],
                 fill=(226, 210, 170))
    for i in range(5):
        cx = hx + 18 + i * 36
        draw.rectangle([cx, hy + 8, cx + 10, y + h], fill=(200, 182, 140))
    for i in range(4):
        wx = hx + 34 + i * 44
        draw.rectangle([wx, hy + 14, wx + 16, hy + 30], fill=(255, 200, 60))
    # fire bottom-right
    fx, fy = x + w - 70, y + h - 34
    draw.polygon([(fx, fy + 26), (fx + 14, fy), (fx + 26, fy + 18),
                  (fx + 40, fy + 4), (fx + 52, fy + 26)], fill=ORANGE)
    draw.polygon([(fx + 12, fy + 26), (fx + 24, fy + 10), (fx + 36, fy + 26)],
                 fill=(255, 220, 80))
    # Ukrainian flag
    draw.rectangle([x + 12, y + h - 26, x + 44, y + h - 14], fill=(0, 87, 183))
    draw.rectangle([x + 12, y + h - 14, x + 44, y + h - 2], fill=(255, 215, 0))


def scene_train(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(238, 164, 66))
    draw.polygon([(x, y + h), (x + 110, y + 22), (x + 210, y + h)], fill=(122, 82, 48))
    draw.polygon([(x + 150, y + h), (x + 260, y + 34), (x + w, y + h)],
                 fill=(96, 64, 38))
    # green train
    tx, ty, tw, th = x + 28, y + 48, w - 56, 44
    draw.rectangle([tx, ty, tx + tw, ty + th], fill=(34, 120, 60))
    draw.rectangle([tx, ty, tx + tw, ty + 8], fill=(24, 90, 44))
    for i in range(5):
        wx = tx + 16 + i * 48
        draw.rectangle([wx, ty + 14, wx + 30, ty + 30], fill=(255, 220, 90))
    draw.ellipse([tx + 18, ty + th - 2, tx + 38, ty + th + 12], fill=(30, 30, 30))
    draw.ellipse([tx + tw - 38, ty + th - 2, tx + tw - 18, ty + th + 12],
                 fill=(30, 30, 30))
    # sign + star badge
    draw.rectangle([tx + 70, ty - 16, tx + 200, ty + 2], fill=WHITE)
    sf = font(SANS_B, 12)
    draw.text((tx + 135, ty - 15), "TO PYONGYANG", font=sf, fill=INK, anchor="ma")
    draw.ellipse([x + w - 34, y + 8, x + w - 14, y + 28], fill=RED)
    draw.text((x + w - 24, y + 18), "*", font=font(SANS_B, 16), fill=WHITE,
              anchor="mm")


def scene_climate(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    vf = font(SANS_B, 44)
    draw.text((x + 14, y + 2), "+2.05 \u00b0C", font=vf, fill=WHITE)
    sf = font(SANS_B, 13)
    draw.text((x + 14, y + 48), "15 DAYS AT OR ABOVE 2 \u00b0C \u00b7 PRELIMINARY",
              font=sf, fill=GOLD)
    # dashed 2C line with its label clear of the bars and the sub
    ly = y + 82
    for dx in range(x + 10, x + w - 10, 14):
        draw.line([dx, ly, dx + 8, ly], fill=WHITE, width=2)
    lf = font(SANS_B, 12)
    draw.text((x + 14, y + 66), "2 \u00b0C", font=lf, fill=WHITE)
    # ascending bars 1990 -> 2026, baseline y+96
    base = y + 96
    bw = 26
    cols = [TEAL, TEAL, (80, 170, 120), (200, 170, 60), (220, 140, 40),
            ORANGE, (220, 90, 40), RED, RED]
    for i in range(9):
        bh = 5 + i * 3
        bx = x + 14 + i * (bw + 6)
        draw.rectangle([bx, base - bh, bx + bw, base], fill=cols[i])
    yf = font(SANS_B, 12)
    draw.text((x + 14, y + 98), "1990", font=yf, fill=WHITE)
    draw.text((x + w - 46, y + 98), "2026", font=yf, fill=WHITE)


def card_scene(draw, kind, x, y, w, h):
    """Small flat scene for a story card (42 px tall)."""
    if kind == "riyadh":
        draw.rectangle([x, y, x + w, y + h], fill=(30, 50, 90))
        for bx, bh in [(8, 26), (34, 34), (66, 22), (96, 30)]:
            draw.rectangle([x + bx, y + h - bh, x + bx + 24, y + h], fill=(200, 200, 190))
        draw.ellipse([x + 140, y + 2, x + 176, y + 38], fill=ORANGE)
        draw.ellipse([x + 150, y + 12, x + 166, y + 28], fill=(255, 220, 80))
    elif kind == "gaza":
        draw.rectangle([x, y, x + w, y + h], fill=(120, 150, 180))
        for tx in (10, 70, 130):
            draw.polygon([(x + tx, y + h), (x + tx + 26, y + 12),
                          (x + tx + 52, y + h)], fill=(240, 230, 200))
        for rx in (30, 80, 140, 170):
            draw.line([x + rx, y + 4, x + rx - 4, y + 16], fill=WHITE, width=2)
    elif kind == "boat":
        draw.rectangle([x, y, x + w, y + h], fill=(140, 180, 210))
        draw.rectangle([x, y + 26, x + w, y + h], fill=(30, 90, 150))
        draw.polygon([(x + 80, y + 6), (x + 80, y + 26), (x + 112, y + 26)],
                     fill=WHITE)
        draw.polygon([(x + 60, y + 24), (x + 130, y + 24), (x + 120, y + 36),
                      (x + 70, y + 36)], fill=(120, 60, 30))
    elif kind == "court":
        draw.rectangle([x, y, x + w, y + h], fill=(210, 200, 180))
        draw.rectangle([x + 40, y + 10, x + w - 40, y + h], fill=(240, 235, 220))
        draw.polygon([(x + 34, y + 12), (x + w // 2, y + 4), (x + w - 34, y + 12)],
                     fill=(200, 60, 50))
        for i in range(4):
            cx = x + 58 + i * 28
            draw.rectangle([cx, y + 16, cx + 8, y + h], fill=(180, 170, 150))
    elif kind == "space":
        draw.rectangle([x, y, x + w, y + h], fill=(10, 16, 40))
        draw.ellipse([x + 12, y + 8, x + 52, y + 48], fill=(40, 110, 200))
        draw.ellipse([x + 22, y + 16, x + 44, y + 38], fill=(60, 160, 90))
        draw.rectangle([x + 130, y + 16, x + 150, y + 26], fill=(200, 200, 200))
        draw.line([x + 110, y + 21, x + 130, y + 21], fill=GOLD, width=3)
        draw.line([x + 150, y + 21, x + 170, y + 21], fill=GOLD, width=3)
    elif kind == "papua":
        draw.rectangle([x, y, x + w, y + h], fill=(200, 120, 60))
        for hx in (12, 76, 140):
            draw.rectangle([x + hx, y + 22, x + hx + 44, y + h], fill=(120, 80, 50))
            draw.polygon([(x + hx - 4, y + 22), (x + hx + 22, y + 6),
                          (x + hx + 48, y + 22)], fill=(90, 55, 35))
        for fx in (30, 96, 158):
            draw.polygon([(x + fx, y + 20), (x + fx + 7, y + 2),
                          (x + fx + 14, y + 20)], fill=(255, 220, 60))
    elif kind == "rain":
        draw.rectangle([x, y, x + w, y + h], fill=(110, 120, 130))
        draw.polygon([(x, y + h), (x + 60, y + 22), (x + 130, y + h)], fill=(70, 110, 70))
        draw.polygon([(x + 110, y + h), (x + 170, y + 26), (x + w, y + h)],
                     fill=(50, 90, 60))
        for rx in (20, 60, 100, 140, 175):
            draw.line([x + rx, y + 6, x + rx - 5, y + 20], fill=(180, 210, 240), width=2)
    elif kind == "senate":
        draw.rectangle([x, y, x + w, y + h], fill=(200, 195, 185))
        draw.ellipse([x + 76, y - 6, x + 116, y + 18], fill=(240, 235, 220))
        draw.rectangle([x + 30, y + 16, x + w - 30, y + h], fill=(245, 240, 225))
        for i in range(5):
            cx = x + 44 + i * 24
            draw.rectangle([cx, y + 20, cx + 8, y + h], fill=(180, 170, 150))
    elif kind == "syringe":
        draw.rectangle([x, y, x + w, y + h], fill=(230, 240, 245))
        draw.rectangle([x + 20, y + 16, x + 44, y + 34], fill=(180, 200, 220))
        draw.rectangle([x + 26, y + 10, x + 38, y + 16], fill=(120, 140, 170))
        draw.line([x + 60, y + 30, x + 150, y + 10], fill=(150, 150, 150), width=5)
        draw.polygon([(x + 150, y + 6), (x + 168, y + 10), (x + 150, y + 14)],
                     fill=(150, 150, 150))
        draw.rectangle([x + 58, y + 26, x + 78, y + 36], fill=RED)
    elif kind == "satellite":
        draw.rectangle([x, y, x + w, y + h], fill=(12, 18, 44))
        draw.ellipse([x + 8, y + 4, x + 60, y + 44], fill=None, outline=(120, 140, 180), width=2)
        draw.rectangle([x + 86, y + 16, x + 106, y + 28], fill=(200, 200, 200))
        draw.rectangle([x + 60, y + 18, x + 86, y + 26], fill=(40, 90, 180))
        draw.rectangle([x + 106, y + 18, x + 132, y + 26], fill=(40, 90, 180))
        draw.ellipse([x + 150, y + 10, x + 158, y + 18], fill=WHITE)


PILL_COLOR = {"CONFIRMED": GREEN, "REPORTED": BLUE, "PREVIEW": PURPLE}


# ---------------------------------------------------------------- data
NUMBERS = [
    ("25", "KILLED IN UKRAINE", "(DEC 2)"),
    ("224", "FEARED DEAD AT SEA", "(DEC 1)"),
    ("+2.05 \u00b0C", "NOVEMBER OVER 2 \u00b0C", "(DEC 2, PRELIM.)"),
    ("20,000+", "GAZA TENTS FLOODED", "(DEC 2)"),
    ("38+", "KILLED IN PAPUA", "(DEC 3)"),
    ("$95.53", "BRENT CRUDE PER BARREL", "(DEC 3, 0205 GMT)"),
]

TIMELINE = ("WED 2 DEC Kyiv strikes \u2192 01:59 AST Riyadh hit \u2192 OVERNIGHT "
            "918 drones claimed \u2192 10:00 EST Huang testifies \u2192 "
            "THURSDAY Kim home \u2192 20:14 UTC Clipper")

HEROES = [
    dict(scene="kyiv", pills=[("25 KILLED", RED, "left"), ("CONFIRMED", GREEN, "right")],
         kicker="EUROPE \u00b7 WAR", headline="Russia strikes kill 25",
         deck="Strikes Wed 2 Dec; six at bus station. \u2014 BBC",
         why="WHY IT MATTERS \u2014 Long-range strikes escalate."),
    dict(scene="train", pills=[("FIRST IN 44 YEARS", RED, "left"), ("CONFIRMED", GREEN, "right")],
         kicker="EAST ASIA \u00b7 DIPLOMACY", headline="Kim goes home from China",
         deck="Kim toured Tianjin, left by train. \u2014 Reuters",
         why="WHY IT MATTERS \u2014 Historic first in 44 years."),
    dict(scene="climate", pills=[("REPORTED \u00b7 DEC 2", BLUE, "right")],
         kicker="GLOBAL \u00b7 CLIMATE", headline="First month on record above 2 \u00b0C",
         deck="November 2026, preliminary ERA5. \u2014 Copernicus",
         why="WHY IT MATTERS \u2014 Preliminary data; one month is not the Paris goal."),
]

# (number, scene, headline, deck, source, pill, badge)
CARDS = [
    (4, "riyadh", "DEBRIS HITS RIYADH TOWER", "Four hurt as missile downed.",
     "REUTERS \u00b7 ONE TURN", "CONFIRMED", "4 HURT"),
    (5, "gaza", "GAZA TENTS FLOODED", "20,000+ tents flooded (Dec 2).",
     "GAZA MEDIA OFFICE \u00b7 REUTERS", "REPORTED", "20,000+"),
    (6, "boat", "224 FEARED DEAD AT SEA", "224 dead Dec 1, official says.",
     "BBC \u00b7 ONE TURN", "REPORTED", "224"),
    (7, "court", "KIM KEON HEE TERM UPHELD", "Ex-first lady term upheld.",
     "REUTERS \u00b7 ONE TURN", "CONFIRMED", "5 YEARS"),
    (8, "space", "CLIPPER FLIES PAST EARTH", "20:14 UTC flyby past Earth.",
     "NASA JPL \u00b7 EARTHSKY", "REPORTED", "20:14"),
    (9, "papua", "38 KILLED IN PAPUA", "Ministry toll, Dec 3; earlier count 17.",
     "MINISTRY VIA AMNESTY \u00b7 ONE TURN", "REPORTED", "38"),
    (10, "rain", "RECORD RAIN IN CALIFORNIA", "10+ inches; 3 dead, Dec 1\u20132.",
     "AP \u00b7 ONE TURN", "CONFIRMED", "10+ IN"),
    (11, "senate", "HUANG: CHIPS WERE SMUGGLED", "Tells Senate some chips reached China.",
     "ONE TURN", "REPORTED", "SENATE"),
    (12, "syringe", "CONGO TRIALS EBOLA VACCINE", "First doses in Bunia (Nov 30).",
     "RFI \u00b7 ONE TURN", "REPORTED", "NOV 30"),
    (13, "satellite", "CHINA TESTED SPACE WEAPON", "Pentagon confirms Oct test.",
     "AP \u00b7 ONE TURN", "CONFIRMED", "OCT"),
]

TAIL = [
    "NATO \u2014 Rubio warns war may spread",
    "POPE \u2014 Settler attacks \u2018racist\u2019",
    "SUDAN \u2014 UAE quits Quad; famine risk",
    "KENYA \u2014 Oil production begins",
    "PNG \u2014 Rejects Bougainville vote",
    "COURT \u2014 Weighs AR-15 rifle bans",
    "INDIA \u2014 Passes seats redraw bill",
    "MLB \u2014 Locks out players; 2027 in doubt",
    "FORT HOOD \u2014 Execution cleared",
    "OIL \u2014 Oil high amid Hormuz tensions",
    "YEN \u2014 Yen passes 160 per dollar",
    "KYIV MALL \u2014 Kyiv mall strike kills 4",
    "AUSTRALIA \u2014 Heatwave; 40 \u00b0C forecast",
    "ICC \u2014 Ressa ends Duterte testimony",
    "EL SALVADOR \u2014 500+ face mass trial",
    "SYRIA \u2014 Ex-general sent to France",
    "BOLIVIA \u2014 Ex-general jailed 15 years",
    "LEBANON \u2014 UN: war crimes, reasonable grounds (Dec 1)",
]

NOT_TEXT = ("NOT 3 DECEMBER \u2014 Buffett died Tue 1 Dec \u00b7 Epstein bill: "
            "Senate Wed 2 Dec, House 419-4 Tue 1 Dec \u00b7 Kyiv was struck Wed "
            "2 Dec \u2014 today, Kyiv counts the dead \u00b7 Kim arrived Mon 1 Dec "
            "\u2014 the visit ends today")

FOOTER = ("Sources: BBC, CNN, Reuters, The Guardian, AP, RFI, NASA JPL, "
          "Copernicus, EarthSky, One Turn \u2014 3 Dec 2026. Drawn scenes, "
          "not photos. Original artwork.")

# map pins: (story number, x, y) in image coords; stars for space, thermo for climate
PINS = [(1, 205, 780), (2, 308, 782), (4, 248, 808), (5, 234, 822),
        (6, 168, 812), (7, 326, 800), (9, 340, 845), (10, 40, 800),
        (11, 72, 792), (12, 218, 838)]
STARS = [(352, 762), (335, 772)]
THERMO = (272, 858)


def fit_tail(draw, items, col_w, max_lines_per_col):
    """Drop tail items 28/29/30 (original numbers) first if a column
    would exceed max_lines_per_col wrapped lines at 14pt. Survivors
    are renumbered sequentially from 14."""
    fnt = font(SANS_B, 14)
    pool = list(enumerate(items, start=14))
    dropped = set()
    while True:
        kept = [(n, t) for n, t in pool if n not in dropped]
        kept = [(14 + i, t) for i, (_, t) in enumerate(kept)]
        half = (len(kept) + 1) // 2
        worst = 0
        for col in (kept[:half], kept[half:]):
            lines = sum(len(wrap(draw, f"{n}. {t}", fnt, col_w))
                        for n, t in col)
            worst = max(worst, lines)
        if worst <= max_lines_per_col:
            return kept, worst
        for target in (28, 29, 30):
            if target not in dropped and any(n == target for n, _ in pool):
                dropped.add(target)
                break
        else:
            return kept, worst


# ---------------------------------------------------------------- layout
def main():
    img = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(img)

    # --- tail fit first: it decides the honest story count
    tail, tail_lines = fit_tail(draw, TAIL, 300, 10)
    total_stories = 13 + len(tail)

    # --- 1. masthead 0-78
    draw.rectangle([0, 0, W, 78], fill=NAVY)
    kf = font(SANS_B, 14)
    draw.text((16, 8), "THE WORLD IN ONE DAY", font=kf, fill=GOLD)
    rf = font(SANS_B, 12)
    rtext = "DRAWN SCENES, NOT PHOTOS"
    draw.text((W - 16 - text_w(draw, rtext, rf), 9), rtext, font=rf, fill=WHITE)
    df = font(SERIF_B, 60)
    draw.text((W // 2, 16), "Thursday 3 December 2026", font=df, fill=WHITE,
              anchor="ma")

    # --- 2. subtitle 78-104
    sf = font(SANS_B, 14)
    sub = (f"{total_stories} stories \u00b7 10 regions \u2014 Kyiv counts the dead, "
           "Kim heads home, November breaks 2 \u00b0C")
    draw.text((16, 83), sub, font=sf, fill=INK)

    # --- 3. numbers strip 104-182
    draw.rectangle([0, 104, W, 182], fill=NAVY)
    hf = font(SANS_B, 13)
    draw.text((16, 108), "THURSDAY IN NUMBERS", font=hf, fill=GOLD)
    vf = font(SANS_B, 32)
    lf = font(SANS_B, 11)
    tf = font(SANS_B, 10)
    col_w, gap, x0 = 160, 6, 17
    for i, (val, lab, tag) in enumerate(NUMBERS):
        cx = x0 + i * (col_w + gap)
        draw.text((cx + col_w // 2, 124), val, font=vf, fill=WHITE, anchor="ma")
        draw.text((cx + col_w // 2, 158), lab, font=lf, fill=GOLD, anchor="ma")
        draw.text((cx + col_w // 2, 171), tag, font=tf, fill=GOLD, anchor="ma")

    # --- 4. timeline 182-202
    tf13 = font(SANS_B, 13)
    draw.text((16, 185), TIMELINE, font=tf13, fill=INK)

    # --- 5. heroes 202-448
    hx0, hw, hgap = 12, 326, 11
    for i, hero in enumerate(HEROES):
        x = hx0 + i * (hw + hgap)
        scene_fn = {"kyiv": scene_kyiv, "train": scene_train,
                    "climate": scene_climate}[hero["scene"]]
        scene_fn(draw, x, 202, hw, 108)
        for text, color, side in hero["pills"]:
            if side == "left":
                pill(draw, x + 8, 210, text, color, size=12)
            else:
                pill(draw, 0, 210, text, color, size=12, right=x + hw - 8)
        kf2 = font(SANS_B, 12)
        draw.text((x, 316), hero["kicker"], font=kf2, fill=RED)
        hf30 = font(SERIF, 30)
        lines = wrap(draw, hero["headline"], hf30, hw)
        draw_lines(draw, x, 332, lines, hf30, INK, 33)
        df13 = font(SANS_B, 13)
        draw.text((x, 400), hero["deck"], font=df13, fill=INK)
        why = wrap(draw, hero["why"], df13, hw)
        draw_lines(draw, x, 416, why, df13, INK, 16)

    # --- 6. cards 452-724, two rows of five
    cw, cgap, cx0 = 192, 9, 14
    for idx, (num, kind, head, deck, src, pstat, badge_txt) in enumerate(CARDS):
        row, col = divmod(idx, 5)
        x = cx0 + col * (cw + cgap)
        y = 452 + row * 136
        draw.rectangle([x, y, x + cw, y + 132], fill=WHITE, outline=(200, 190, 170))
        card_scene(draw, kind, x + 1, y + 1, cw - 2, 42)
        badge(draw, x + 16, y + 16, str(num), size=12)
        pill(draw, 0, y + 6, pstat, PILL_COLOR[pstat], size=12, right=x + cw - 6)
        hf17 = font(SANS_B, 17)
        lines = wrap(draw, head, hf17, cw - 12)
        draw_lines(draw, x + 6, y + 48, lines[:2], hf17, INK, 20)
        df14 = font(SANS_B, 14)
        dlines = wrap(draw, deck, df14, cw - 12)
        draw_lines(draw, x + 6, y + 88, dlines[:2], df14, INK, 16)
        sf11 = font(SANS_R, 11)
        draw.text((x + 6, y + 120), src, font=sf11, fill=GREY)

    # --- 7. bottom split 728-926: map left, tail right
    # map
    mf = font(SANS_B, 13)
    draw.text((14, 730), "WHERE IT HAPPENED \u2014 13 STORIES PINNED",
              font=mf, fill=INK)
    mx, my, mw, mh = 14, 752, 364, 128
    draw.rectangle([mx, my, mx + mw, my + mh], fill=LIGHT, outline=(200, 190, 170))
    for ex, ey, rx, ry in [(70, 800, 55, 26), (100, 852, 24, 18),
                           (200, 778, 30, 14), (216, 826, 28, 30),
                           (300, 792, 62, 26), (342, 852, 22, 11)]:
        draw.ellipse([ex - rx, ey - ry, ex + rx, ey + ry], fill=BEIGE)
    pf = font(SANS_B, 10)
    for num, px, py in PINS:
        draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                     outline=WHITE, width=1)
        draw.text((px, py), str(num), font=pf, fill=WHITE, anchor="mm")
    import math
    for sx, sy in STARS:
        pts = []
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5
            r = 9 if k % 2 == 0 else 4
            pts.append((sx + r * math.cos(ang), sy + r * math.sin(ang)))
        draw.polygon(pts, fill=GOLD, outline=WHITE)
    tx, ty = THERMO
    draw.ellipse([tx - 8, ty - 8, tx + 8, ty + 8], fill=RED, outline=WHITE, width=1)
    draw.text((tx, ty), "C", font=pf, fill=WHITE, anchor="mm")
    leg = font(SANS_R, 11)
    draw.text((14, 886), "Red pin = featured story \u00b7 star = space \u00b7",
              font=leg, fill=INK)
    draw.text((14, 900), "thermometer = global. Green = confirmed \u00b7",
              font=leg, fill=INK)
    draw.text((14, 914), "Blue = reported \u00b7 Purple = preview",
              font=leg, fill=INK)

    # tail
    thf = font(SANS_B, 14)
    draw.text((392, 730), f"ALSO ON 3 DECEMBER \u2014 {len(tail)} MORE",
              font=thf, fill=INK)
    tf14 = font(SANS_B, 14)
    half = (len(tail) + 1) // 2
    for ci, col in enumerate((tail[:half], tail[half:])):
        tx0 = 392 + ci * 308
        yy = 754
        for n, t in col:
            lines = wrap(draw, f"{n}. {t}", tf14, 300)
            yy = draw_lines(draw, tx0, yy, lines, tf14, INK, 17)

    # --- 8. NOT box 926-984
    draw.rectangle([12, 926, W - 12, 984], outline=RED, width=2)
    nf = font(SANS_B, 13)
    nlines = wrap(draw, NOT_TEXT, nf, W - 48)
    draw_lines(draw, 24, 932, nlines, nf, RED, 17)

    # --- 9. footer 984-1024
    ff = font(SANS_R, 11)
    draw.text((W // 2, 998), FOOTER, font=ff, fill=GREY, anchor="ma")

    img.save("entry.png", optimize=True)
    print(f"stories={total_stories} tail_items={len(tail)} "
          f"tail_lines={tail_lines}")
    print("saved entry.png")


if __name__ == "__main__":
    main()
