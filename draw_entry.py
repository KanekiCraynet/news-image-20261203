#!/usr/bin/env python3
"""Draw entry.png v2: a one-page newspaper front page summing up world news
of Thursday 3 December 2026, illustration-led (evolved newspaper):
3 large hero scenes + 10 small scenes, numbers strip, UTC timeline,
pinned world map, numbered tail (32 stories), NOT-3-DECEMBER box.

Every fact comes from SOURCES.md (verified 3 Dec 2026; additions verified
~18:30 WIB 3 Dec 2026). No fact was invented. Run: python3 draw_entry.py
-> writes entry.png (1024x1024, < 1 MiB). Deterministic: fixed text, fonts,
colours and layout, no timestamps, no network, no randomness.

Layout per analysis/LAYOUT-SPEC-V2.md, with recorded deviations (see
DEVIATIONS in this header; each is also flagged where it occurs):
 D1 Small-card numeral moved into the art (22 px circle, top-left inside
    the scene) and the headline given the full 179 px card width. The
    spec's numeral-left layout (headline at cx+32, width 155 px) cannot
    hold the spec's own 18 pt headlines: "KIM KEON HEE" is 162 px,
    "TERM UPHELD" 156 px, "CLIPPER FLIES" 158 px, "KILLED IN PAPUA"
    185 px, "FLOODS CALIFORNIA" 223 px. Heroes keep the spec layout.
 D2 Numbers strip is 56 px tall (120-176) and the timeline 24 px
    (176-200); gap to the hero row is 2 px, not 8. The spec's 46 px
    strip cannot stack a 13 pt heading + 28 pt figures + 11 pt labels:
    measured DejaVu ink boxes put 28 pt digits 5-26 px below the text
    origin, so the labels must sit at y164, past a 46 px strip.
 D3 Map pin 5 (Gaza) is offset (-14,+10), not the spec's (+14,-10):
    (+14,-10) lands 16 px from pin 4 (Riyadh) and the two r8 pins touch.
 D4 Map legend line 1 drops the "number = story number" clause (pins are
    self-evidently numbered); the pill legend is the map panel's 2nd
    legend line. The spec's full legend line is 448 px > the 360 px panel.
 D5 Copy shortened to fit the spec's own widths at the spec's floor
    sizes (never shrunk a font): hero headlines "RUSSIA STRIKES KILL 25"
    / "KIM GOES HOME FROM CHINA" / "FIRST MONTH ABOVE 2 °C"; hero decks
    and WHY lines trimmed; small headlines "17 KILLED IN PAPUA",
    "RECORD RAIN IN CALIFORNIA", "224 FEARED DEAD AT SEA",
    "HUANG FACES SENATE"; small decks trimmed (see data below).
    All shortened copy keeps the verified facts; full facts are in
    SOURCES.md.
 D6 Timeline has 5 events: the spec's drop order (drop 7, then 3) was
    applied because 6 terse events measure 1151 px > 976 px at 13 pt.
 D7 Numbers strip figure 5 is "$95.53 Brent" (BRENT CRUDE PER BARREL),
    not the spec's 160 yen per dollar. Brent $95.53 is the Thu 3 Dec
    02:05 GMT figure; the yen 161.47 peak was Wed 2 Dec. The yen is
    kept as tail item 25 ("Yen passes 160 per dollar").
 D8 Card 13 (space weapon) pill is CONFIRMED, not the spec's REPORTED.
    Defensible under the spec section 7 pill definition: Fox News + AP
    are two named outlets, which is the CONFIRMED criterion.
 D9 Card 7 headline drops ": 5 YEARS" from the spec headline ("KIM KEON
    HEE TERM UPHELD: 5 YEARS"); the fact is retained as the "5 YEARS"
    art badge on the same card.
 D10 Card 13 headline drops the "PENTAGON: " prefix ("CHINA TESTED SPACE
     WEAPON"); geometrically forced — "PENTAGON: CHINA" measures 200 px
     at 18 pt, wider than the 179 px card width. Pentagon is retained
     in the deck ("Pentagon confirms Oct test.").

Date discipline: Kyiv strikes Wed 2 Dec (toll "at least 25 across
Ukraine", BBC; Kyiv itself 9-10, Kharkiv bus station 6); Epstein bill
Senate Wed 2 Dec / House 419-4 Tue 1 Dec (NOT-3-DEC box only);
November 2.05 degC first reported Dec 2 (labelled); Mauritania 224
(Dec 1, local official via BBC, conflicting lower counts); Gaza
20,000+ tents (Gaza Government Media Office, storm Dec 2, updated
Dec 3); Kim Keon Hee 5-year term upheld Thu 3 Dec (total now 9 incl.
a separate 4-year term); Europa Clipper flyby Thu 3 Dec 20:14 UTC;
Nvidia hearing is a preview ("faces", no outcome); Buffett died
Tue 1 Dec (brief only, labelled). DO NOT USE: "Kyiv 24 dead",
"Michael Caine died 1 Dec", "Estonia border shut 1 Dec".
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (20, 20, 20)
NAVY = (18, 33, 61)
RED = (178, 34, 34)
BLUE = (27, 77, 146)
GREEN = (37, 107, 71)          # darkened per spec s9 (was v1 46,125,87)
PURPLE = (106, 76, 147)
GOLD = (176, 141, 42)
GOLD_TXT = (255, 214, 90)
GREY = (35, 35, 35)
MUTED = (110, 103, 92)
DATE_GREY = (90, 84, 74)
HAIRLINE = (200, 195, 185)
CARD_OUTLINE = (180, 175, 165)
AMBER = (154, 107, 0)
TEAL = (46, 110, 110)
FIRE = (232, 106, 28)
BROWN = (128, 64, 32)
MAP_OCEAN = (220, 232, 240)
MAP_LAND = (232, 223, 200)
MAP_OUTLINE = (180, 175, 165)
WHITE = (255, 255, 255)
CREAM = (232, 220, 192)
SLATE = (74, 90, 106)
SKY_NIGHT = (18, 33, 61)
TRAIN_GREEN = (46, 125, 87)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def fnt(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, font, max_w):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def pill(d, x_right, y_top, text, font, fill, pad):
    """Verification pill, top-right inside art. Returns width."""
    w = d.textlength(text, font=font) + 2 * pad
    h = font.size + 2 * pad
    d.rounded_rectangle([x_right - w, y_top, x_right, y_top + h],
                        radius=h // 2, fill=fill)
    d.text((x_right - w / 2 - d.textlength(text, font=font) / 2,
            y_top + pad - 1), text, font=font, fill=WHITE)
    return w


def badge(d, x, y, text, font, fill=RED, pad=6):
    """Red badge rect with white text. Returns width."""
    w = d.textlength(text, font=font) + 2 * pad
    h = font.size + 2 * pad
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=fill,
                        outline=(120, 20, 20), width=1)
    d.text((x + pad, y + pad - 1), text, font=font, fill=WHITE)
    return w


def num_bug(d, cx, cy, r, num, fill, font):
    """Numbered circle (story number)."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill,
              outline=WHITE, width=1)
    t = str(num)
    d.text((cx - d.textlength(t, font=font) / 2, cy - font.size / 2 - 1),
           t, font=font, fill=WHITE)


# ---------------------------------------------------------------- data ---
# Hero: num, accent, pill, pill_fill, badge, art fn, headline, deck,
# deck source (bold accent, trailing), WHY line, region.
HEROES = [
    (1, RED, "CONFIRMED", GREEN, "25 KILLED", "kyiv",
     "RUSSIA STRIKES KILL 25",
     "Across Ukraine; six at bus station.", "BBC",
     "WHY: Long-range strikes escalate.", "Europe"),
    (2, GREEN, "CONFIRMED", GREEN, "FIRST IN 44 YEARS", "train",
     "KIM GOES HOME FROM CHINA",
     "First state visit in 44 years.", "Reuters",
     "WHY: Kim toured Tianjin, left by train.", "East Asia"),
    (3, BLUE, "CONFIRMED", GREEN, None, "chart",
     "FIRST MONTH ABOVE 2 \u00b0C",
     "Hottest November ever.", "Copernicus",
     "WHY: First month ever above 2 \u00b0C (Dec 2).", "Global/Space"),
]

# Small card: num, accent, pill, pill_fill, art fn, headline, deck,
# source, art badge (or None), region. Accent rotation per spec s2.6.
SMALLS = [
    (4, RED, "CONFIRMED", GREEN, "riyadh",
     "DEBRIS HITS RIYADH TOWER", "Four hurt as missile downed.",
     "REUTERS \u00b7 ONE TURN", None, "Middle East"),
    (5, BLUE, "REPORTED", BLUE, "gaza",
     "GAZA TENTS FLOODED", "20,000+ tents flooded.",
     "GAZA MEDIA OFFICE \u00b7 REUTERS", None, "Middle East"),
    (6, GREEN, "REPORTED", BLUE, "boat",
     "224 FEARED DEAD AT SEA", "224 dead Dec 1, official says.",
     "BBC \u00b7 ONE TURN", None, "Africa"),
    (7, PURPLE, "CONFIRMED", GREEN, "court",
     "KIM KEON HEE TERM UPHELD", "Ex-first lady term upheld.",
     "REUTERS \u00b7 ONE TURN", "5 YEARS", "East Asia"),
    (8, RED, "REPORTED", BLUE, "clipper",
     "CLIPPER FLIES PAST EARTH", "20:14 UTC flyby past Earth.",
     "NASA JPL \u00b7 EARTHSKY", None, "Global/Space"),
    (9, BLUE, "CONFIRMED", GREEN, "papua",
     "17 KILLED IN PAPUA", "Homes burned in Jayapura.",
     "THE GUARDIAN \u00b7 ONE TURN", None, "Southeast Asia"),
    (10, GREEN, "CONFIRMED", GREEN, "california",
     "RECORD RAIN IN CALIFORNIA", "10+ inches; at least 3 dead.",
     "AP \u00b7 ONE TURN", None, "North America"),
    (11, PURPLE, "PREVIEW", PURPLE, "nvidia",
     "HUANG FACES SENATE", "On AI chips reaching China.",
     "BBC \u00b7 ONE TURN", None, "North America"),
    (12, RED, "REPORTED", BLUE, "ebola",
     "CONGO TRIALS EBOLA VACCINE", "First doses in Bunia (Nov 30).",
     "RFI \u00b7 ONE TURN", None, "Africa"),
    (13, BLUE, "CONFIRMED", GREEN, "space",
     "CHINA TESTED SPACE WEAPON", "Pentagon confirms Oct test.",
     "AP \u00b7 ONE TURN", None, "Global/Space"),
]

NUMBERS = [
    ("25", "KILLED IN UKRAINE"),
    ("224", "FEARED DEAD AT SEA \u00b7 DEC 1"),
    ("+2.05 \u00b0C", "NOVEMBER OVER 2 \u00b0C \u00b7 DEC 2"),
    ("20,000+", "GAZA TENTS FLOODED"),
    ("$95.53", "BRENT CRUDE PER BARREL"),
]

# Timeline: 5 events (spec drop order applied, see D6).
TIMELINE = [
    ("01:59 AST", "Riyadh hit"),
    ("OVERNIGHT", "918 drones claimed"),
    ("10:00 EST", "Huang hearing (scheduled)"),
    ("THURSDAY", "Kim home"),
    ("20:14 UTC", "Clipper"),
]

# Tail: num, tag, text (<= 9 words incl. tag), region.
TAIL = [
    (14, "NATO", "Rubio warns war may spread", "Europe"),
    (15, "POPE", "Settler attacks 'racist'", "Middle East"),
    (16, "SUDAN", "UAE quits Quad; famine risk", "Africa"),
    (17, "KENYA", "Oil production begins", "Africa"),
    (18, "PNG", "Rejects Bougainville vote", "Oceania"),
    (19, "COURT", "Weighs AR-15 rifle bans", "North America"),
    (20, "INDIA", "Passes seats redraw bill", "South Asia"),
    (21, "OBIT", "Buffett dies at 96 (Dec 1)", "North America"),
    (22, "MLB", "Locks out players; 2027 in doubt", "North America"),
    (23, "FORT HOOD", "Execution cleared", "North America"),
    (24, "OIL", "Oil high amid Hormuz tensions", "Middle East"),
    (25, "YEN", "Yen passes 160 per dollar", "East Asia"),
    (26, "KYIV MALL", "Kyiv mall strike kills 4", "Europe"),
    (27, "AUSTRALIA", "Heatwave; Sydney 40 \u00b0C", "Oceania"),
    (28, "ICC", "Ressa ends Duterte testimony", "Southeast Asia"),
    (29, "EL SALVADOR", "500+ face mass trial", "North America"),
    (30, "SYRIA", "Ex-general sent to France", "Middle East"),
    (31, "BOLIVIA", "Ex-general jailed 15 years", "South America"),
    (32, "LEBANON", "UN: war crimes (Dec 1)", "Middle East"),
]

REGION_COLOUR = {
    "Europe": RED, "Middle East": BLUE, "East Asia": GREEN,
    "Southeast Asia": PURPLE, "South Asia": AMBER, "Africa": TEAL,
    "North America": NAVY, "Oceania": (176, 84, 12),
    "South America": BROWN, "Global/Space": DATE_GREY,
}

TOTAL_STORIES = len(HEROES) + len(SMALLS) + len(TAIL)
REGIONS = sorted({r for _h in HEROES for r in [_h[10]]}
                 | {r for _s in SMALLS for r in [_s[9]]}
                 | {r for _t in TAIL for r in [_t[3]]})
SUBTITLE = (f"{TOTAL_STORIES} stories \u00b7 {len(REGIONS)} regions "
            "\u2014 Kyiv counts the dead, Kim heads home, "
            "November breaks 2 \u00b0C")
NOT1_LABEL = "NOT 3 DECEMBER \u2014 "
NOT1_REST = ("Buffett died Tue 1 Dec \u00b7 Epstein bill: Senate Wed 2 Dec, "
             "House 419-4 Tue 1 Dec \u00b7 Kim arrived Beijing Mon 1 Dec")
NOT2 = ("Nvidia hearing is Thu 3 Dec, 10:00 Washington \u2014 a preview, "
        "not an outcome.")
CREDIT = ("Sources: BBC, CNN, Reuters, The Guardian, AP, RFI, NASA JPL, "
          "Copernicus, EarthSky, One Turn \u2014 3 Dec 2026. Drawn scenes, "
          "not photos. Original artwork.")
MAP_TITLE = "WHERE IT HAPPENED \u2014 13 STORIES PINNED"
TAIL_TITLE = "ALSO ON 3 DECEMBER \u2014 19 MORE"
MAP_LEGEND1 = "Red pin = featured story \u00b7 star = space \u00b7 thermometer = global"
MAP_LEGEND2 = "Green = confirmed \u00b7 Blue = reported \u00b7 Purple = preview"

# Refuse to render while any placeholder remains.
_ALL_STRINGS = (
    [SUBTITLE, NOT1_LABEL, NOT1_REST, NOT2, CREDIT, MAP_TITLE, TAIL_TITLE,
     MAP_LEGEND1, MAP_LEGEND2]
    + [s for _n in NUMBERS for s in _n]
    + [s for _t in TIMELINE for s in _t]
    + [s for _h in HEROES for s in (_h[2], _h[4] or "", _h[6], _h[7], _h[8], _h[9])]
    + [s for _s in SMALLS for s in (_s[2], _s[5], _s[6], _s[7], _s[8] or "")]
    + [f"{_n}. {_tag} \u2014 {_txt}" for _n, _tag, _txt, _r in TAIL])
for _s in _ALL_STRINGS:
    assert "[VERIFY]" not in _s, f"unresolved placeholder: {_s!r}"
assert TOTAL_STORIES == 32, f"story total {TOTAL_STORIES} != 32"
assert len(REGIONS) == 10, f"region count {len(REGIONS)} != 10: {REGIONS}"
for _n, _tag, _txt, _r in TAIL:
    assert len((_tag + " " + _txt).split()) <= 9, f"tail {_n} too long"

# ---------------------------------------------------------------- scenes --
# Pillow primitives only. Each scene draws inside (x, y, x+w, y+h):
# heroes 317x140, small cards 187x56. One dominant shape + one accent.

def scene_kyiv(d, x, y):
    d.rectangle([x, y, x + 317, y + 140], fill=SKY_NIGHT)
    # left tower block with lit windows
    d.rectangle([x + 10, y + 30, x + 55, y + 140], fill=(38, 48, 66))
    for wx in (x + 18, x + 34):
        for wy in (y + 40, y + 62, y + 84):
            d.rectangle([wx, wy, wx + 8, wy + 10], fill=GOLD_TXT)
    # opera house facade + pediment + columns + arched windows
    d.rectangle([x + 60, y + 55, x + 257, y + 140], fill=CREAM)
    d.polygon([(x + 60, y + 55), (x + 257, y + 55), (x + 158, y + 30)],
              fill=(201, 185, 143))
    for cx0 in (x + 75, x + 105, x + 135, x + 165, x + 195):
        d.rectangle([cx0, y + 60, cx0 + 10, y + 140], fill=(201, 185, 143))
    for ax in (x + 95, x + 159, x + 223):
        d.ellipse([ax - 11, y + 69, ax + 11, y + 91], fill=GOLD_TXT)
        d.rectangle([ax - 11, y + 80, ax + 11, y + 115], fill=GOLD_TXT)
    d.rectangle([x + 149, y + 120, x + 169, y + 140], fill=(60, 50, 40))
    # fire at the tower base + smoke + drones
    d.ellipse([x + 262, y + 105, x + 302, y + 135], fill=FIRE)
    d.ellipse([x + 272, y + 95, x + 312, y + 125], fill=RED)
    d.polygon([(x + 275, y + 110), (x + 285, y + 80), (x + 295, y + 110)],
              fill=FIRE)
    d.polygon([(x + 290, y + 112), (x + 298, y + 88), (x + 306, y + 112)],
              fill=RED)
    d.ellipse([x + 270, y + 60, x + 295, y + 80], fill=(138, 143, 152))
    d.ellipse([x + 285, y + 40, x + 308, y + 58], fill=(138, 143, 152))
    d.ellipse([x + 300, y + 22, x + 316, y + 38], fill=(138, 143, 152))
    for dx0, dy0, s in ((x + 230, y + 18, 8), (x + 272, y + 12, 6)):
        d.polygon([(dx0, dy0 - s), (dx0 + s, dy0), (dx0, dy0 + s),
                   (dx0 - s, dy0)], fill=(10, 10, 10))
        d.line([dx0 - s - 4, dy0, dx0 + s + 4, dy0], fill=(10, 10, 10),
               width=2)


def scene_train(d, x, y):
    d.rectangle([x, y, x + 317, y + 70], fill=(232, 163, 61))
    d.rectangle([x, y + 70, x + 317, y + 118], fill=(242, 201, 107))
    d.polygon([(x, y + 118), (x + 80, y + 70), (x + 160, y + 118)],
              fill=SLATE)
    d.polygon([(x + 120, y + 118), (x + 220, y + 78), (x + 317, y + 118)],
              fill=SLATE)
    d.rectangle([x, y + 118, x + 317, y + 140], fill=(58, 58, 58))
    d.line([x, y + 128, x + 317, y + 128], fill=WHITE, width=2)
    d.line([x, y + 134, x + 317, y + 134], fill=(150, 150, 150), width=2)
    for sx0 in (x + 30, x + 90, x + 150, x + 210, x + 270):
        d.line([sx0, y + 124, sx0, y + 138], fill=(150, 150, 150), width=2)
    # green train, side view
    d.rounded_rectangle([x + 25, y + 62, x + 292, y + 108], radius=8,
                        fill=TRAIN_GREEN)
    d.rectangle([x + 25, y + 62, x + 292, y + 72], fill=GREEN)
    for i in range(6):
        d.rectangle([x + 40 + i * 38, y + 78, x + 66 + i * 38, y + 96],
                    fill=GOLD_TXT)
    d.ellipse([x + 53, y + 103, x + 67, y + 117], fill=(30, 30, 30))
    d.ellipse([x + 253, y + 103, x + 267, y + 117], fill=(30, 30, 30))
    # red star on the front car
    d.ellipse([x + 272, y + 82, x + 288, y + 98], fill=RED)
    cx0, cy0 = x + 280, y + 90
    d.polygon([(cx0, cy0 - 5), (cx0 + 1, cy0 - 1), (cx0 + 5, cy0 - 1),
               (cx0 + 2, cy0 + 2), (cx0 + 3, cy0 + 5), (cx0, cy0 + 3),
               (cx0 - 3, cy0 + 5), (cx0 - 2, cy0 + 2), (cx0 - 5, cy0 - 1),
               (cx0 - 1, cy0 - 1)], fill=WHITE)
    # station arch, half-cropped at the right edge
    d.arc([x + 292, y + 88, x + 330, y + 126], 180, 270, fill=WHITE, width=3)


def scene_chart(d, x, y):
    d.rectangle([x, y, x + 317, y + 140], fill=SKY_NIGHT)
    heights = [14, 18, 22, 26, 30, 34, 40, 46, 52, 60, 70, 86]
    for i, ht in enumerate(heights):
        bx0 = x + 14 + i * 20
        col = (62, 142, 138) if i < 8 else (FIRE if i < 10 else RED)
        d.rectangle([bx0, y + 126 - ht, bx0 + 14, y + 126], fill=col)
    for sx0 in range(14, 304, 12):  # dashed 2 degC line at y+60
        d.line([x + sx0, y + 60, x + sx0 + 7, y + 60], fill=WHITE, width=2)
    d.text((x + 262, y + 44), "2 \u00b0C", font=fnt(SANS_B, 12), fill=WHITE)
    d.text((x + 14, y + 6), "+2.05 \u00b0C", font=fnt(SANS_B, 34), fill=WHITE)
    d.text((x + 14, y + 42), "NOVEMBER ABOVE 2 \u00b0C",
           font=fnt(SANS_B, 13), fill=GOLD_TXT)
    d.text((x + 14, y + 128), "1990", font=fnt(SANS, 10),
           fill=(170, 170, 170))
    d.text((x + 272, y + 128), "2026", font=fnt(SANS, 10),
           fill=(170, 170, 170))


def scene_riyadh(d, x, y):
    d.rectangle([x, y, x + 187, y + 56], fill=SKY_NIGHT)
    d.rectangle([x + 20, y + 20, x + 55, y + 56], fill=(70, 84, 100))
    for wx in (x + 28, x + 42):
        for wy in (y + 26, y + 38):
            d.rectangle([wx, wy, wx + 6, wy + 6], fill=GOLD_TXT)
    d.rectangle([x + 70, y + 8, x + 117, y + 56], fill=(90, 106, 122))
    for wx in (x + 78, x + 98):
        for wy in (y + 14, y + 24, y + 34, y + 44):
            d.rectangle([wx, wy, wx + 6, wy + 6], fill=GOLD_TXT)
    d.ellipse([x + 88, y + 12, x + 104, y + 26], fill=FIRE)
    d.ellipse([x + 96, y + 8, x + 110, y + 20], fill=RED)
    d.ellipse([x + 92, y + 2, x + 104, y + 12], fill=(138, 143, 152))
    d.line([x + 150, y + 2, x + 100, y + 16], fill=WHITE, width=2)


def scene_gaza(d, x, y):
    d.rectangle([x, y, x + 187, y + 22], fill=(138, 143, 152))
    d.rectangle([x, y + 22, x + 187, y + 56], fill=CREAM)
    for tx0 in (x + 12, x + 72, x + 132):
        d.polygon([(tx0, y + 40), (tx0 + 20, y + 14), (tx0 + 40, y + 40)],
                  fill=CREAM, outline=(120, 105, 70))
        d.polygon([(tx0 + 16, y + 40), (tx0 + 20, y + 28),
                   (tx0 + 24, y + 40)], fill=(60, 50, 40))
    d.rectangle([x, y + 36, x + 187, y + 56], fill=(62, 124, 166))
    for wy in (y + 42, y + 49):
        d.line([x + 6, wy, x + 60, wy, x + 90, wy - 2, x + 130, wy,
                x + 181, wy], fill=WHITE, width=2)
    for i in range(5):
        d.line([x + 20 + i * 30, y + 4, x + 16 + i * 30, y + 14],
               fill=WHITE, width=2)


def scene_boat(d, x, y):
    d.rectangle([x, y, x + 187, y + 18], fill=(232, 163, 61))
    d.rectangle([x, y + 18, x + 187, y + 56], fill=(46, 90, 122))
    for wy in (y + 28, y + 44):
        d.line([x + 6, wy, x + 60, wy - 2, x + 120, wy, x + 181, wy - 2],
               fill=WHITE, width=2)
    d.polygon([(x + 70, y + 34), (x + 130, y + 28), (x + 122, y + 44),
               (x + 78, y + 46)], fill=(122, 74, 43))
    d.line([x + 100, y + 30, x + 100, y + 12], fill=(43, 43, 43), width=2)
    for fx0, fy0 in ((x + 88, y + 30), (x + 100, y + 29), (x + 112, y + 28)):
        d.ellipse([fx0 - 3, fy0 - 3, fx0 + 3, fy0 + 3], fill=(43, 43, 43))


def scene_court(d, x, y):
    d.rectangle([x, y, x + 187, y + 56], fill=(220, 232, 240))
    d.rectangle([x + 15, y + 18, x + 172, y + 56], fill=(201, 185, 143))
    d.polygon([(x + 15, y + 18), (x + 172, y + 18), (x + 93, y + 6)],
              fill=(201, 185, 143))
    for cx0 in (x + 30, x + 65, x + 100, x + 135):
        d.rectangle([cx0, y + 22, cx0 + 8, y + 56], fill=CREAM)
    d.rectangle([x + 85, y + 40, x + 101, y + 56], fill=(60, 50, 40))
    d.polygon([(x + 70, y + 44), (x + 92, y + 38), (x + 96, y + 46),
               (x + 74, y + 52)], fill=(122, 74, 43))
    d.line([x + 96, y + 42, x + 112, y + 52], fill=(122, 74, 43), width=3)
    d.rectangle([x + 100, y + 50, x + 120, y + 56], fill=(43, 43, 43))


def scene_clipper(d, x, y):
    d.rectangle([x, y, x + 187, y + 56], fill=(14, 22, 38))
    for sx0, sy0 in ((x + 60, y + 8), (x + 90, y + 6), (x + 150, y + 30),
                     (x + 170, y + 12), (x + 70, y + 48), (x + 120, y + 50),
                     (x + 40, y + 20), (x + 160, y + 48)):
        d.ellipse([sx0 - 1, sy0 - 1, sx0 + 1, sy0 + 1], fill=WHITE)
    d.ellipse([x - 18, y + 4, x + 34, y + 56], fill=(62, 124, 166))
    d.polygon([(x + 4, y + 18), (x + 16, y + 14), (x + 22, y + 26),
               (x + 10, y + 32)], fill=(78, 138, 90))
    d.arc([x - 18, y + 4, x + 34, y + 56], 300, 60, fill=WHITE, width=2)
    d.arc([x + 60, y - 20, x + 180, y + 60], 200, 260, fill=WHITE, width=2)
    d.arc([x + 60, y - 20, x + 180, y + 60], 280, 340, fill=WHITE, width=2)
    d.polygon([(x + 108, y + 16), (x + 120, y + 14), (x + 120, y + 22),
               (x + 108, y + 24)], fill=(217, 164, 65))
    d.polygon([(x + 130, y + 12), (x + 138, y + 20), (x + 130, y + 28),
               (x + 122, y + 20)], fill=(217, 164, 65))
    d.polygon([(x + 140, y + 16), (x + 152, y + 14), (x + 152, y + 22),
               (x + 140, y + 24)], fill=(217, 164, 65))


def scene_papua(d, x, y):
    d.rectangle([x, y, x + 187, y + 56], fill=(201, 106, 59))
    d.rectangle([x + 8, y + 34, x + 52, y + 56], fill=(43, 43, 43))
    d.polygon([(x + 4, y + 34), (x + 30, y + 22), (x + 56, y + 34)],
              fill=(43, 43, 43))
    d.rectangle([x + 70, y + 30, x + 120, y + 56], fill=(43, 43, 43))
    d.polygon([(x + 66, y + 30), (x + 95, y + 16), (x + 124, y + 30)],
              fill=(43, 43, 43))
    d.rectangle([x + 132, y + 36, x + 180, y + 56], fill=(43, 43, 43))
    d.polygon([(x + 128, y + 36), (x + 156, y + 24), (x + 184, y + 36)],
              fill=(43, 43, 43))
    d.rectangle([x + 18, y + 40, x + 28, y + 48], fill=WHITE)
    d.polygon([(x + 88, y + 30), (x + 95, y + 10), (x + 102, y + 30)],
              fill=FIRE)
    d.polygon([(x + 92, y + 30), (x + 97, y + 18), (x + 101, y + 30)],
              fill=RED)
    d.ellipse([x + 90, y + 2, x + 112, y + 14], fill=(138, 143, 152))


def scene_california(d, x, y):
    d.rectangle([x, y, x + 187, y + 56], fill=SLATE)
    for i in range(6):
        d.line([x + 14 + i * 28, y + 4, x + 8 + i * 28, y + 18],
               fill=WHITE, width=2)
    d.rectangle([x + 40, y + 32, x + 110, y + 44], fill=(43, 43, 43))
    d.rectangle([x + 55, y + 24, x + 95, y + 34], fill=(43, 43, 43))
    d.rectangle([x + 60, y + 27, x + 72, y + 33], fill=(120, 140, 160))
    d.rectangle([x + 78, y + 27, x + 90, y + 33], fill=(120, 140, 160))
    d.rectangle([x, y + 38, x + 187, y + 56], fill=(62, 124, 166))
    d.line([x + 6, y + 44, x + 60, y + 42, x + 120, y + 44, x + 181, y + 42],
           fill=WHITE, width=2)
    d.rectangle([x + 160, y + 10, x + 168, y + 50], outline=WHITE, width=2)
    d.rectangle([x + 161, y + 18, x + 167, y + 50], fill=GOLD_TXT)


def scene_nvidia(d, x, y):
    d.rectangle([x, y, x + 187, y + 56], fill=SKY_NIGHT)
    d.rectangle([x + 28, y + 8, x + 40, y + 40], fill=RED)
    d.rectangle([x + 147, y + 8, x + 159, y + 40], fill=BLUE)
    d.rectangle([x + 72, y + 8, x + 115, y + 44], fill=TRAIN_GREEN)
    d.rectangle([x + 82, y + 18, x + 105, y + 34], fill=GREEN)
    for px0 in (x + 80, x + 90, x + 100, x + 110):
        d.line([px0, y + 5, px0, y + 8], fill=(200, 200, 200), width=2)
        d.line([px0, y + 44, px0, y + 47], fill=(200, 200, 200), width=2)
    for py0 in (y + 16, y + 26, y + 36):
        d.line([x + 69, py0, x + 72, py0], fill=(200, 200, 200), width=2)
        d.line([x + 115, py0, x + 118, py0], fill=(200, 200, 200), width=2)
    d.rectangle([x + 10, y + 44, x + 177, y + 56], fill=(122, 74, 43))
    d.line([x + 140, y + 44, x + 140, y + 34], fill=(10, 10, 10), width=2)
    d.ellipse([x + 137, y + 29, x + 143, y + 35], fill=(10, 10, 10))
    d.rectangle([x + 30, y + 46, x + 70, y + 54], fill=CREAM)


def scene_ebola(d, x, y):
    d.rectangle([x, y, x + 187, y + 56], fill=PAPER)
    d.rectangle([x + 38, y + 6, x + 46, y + 26], fill=RED)
    d.rectangle([x + 32, y + 12, x + 52, y + 20], fill=RED)
    d.polygon([(x + 70, y + 40), (x + 110, y + 16), (x + 118, y + 24),
               (x + 78, y + 48)], fill=WHITE, outline=BLUE)
    d.line([x + 110, y + 16, x + 124, y + 6], fill=(30, 30, 30), width=2)
    d.line([x + 70, y + 40, x + 60, y + 48], fill=(30, 30, 30), width=3)
    d.rectangle([x + 130, y + 30, x + 148, y + 50], fill=(62, 124, 166))
    d.rectangle([x + 134, y + 24, x + 144, y + 30], fill=(30, 30, 30))
    d.rounded_rectangle([x + 120, y + 44, x + 180, y + 56], radius=4,
                        fill=(201, 168, 106))


def scene_space(d, x, y):
    d.rectangle([x, y, x + 187, y + 56], fill=(14, 22, 38))
    for sx0, sy0 in ((x + 20, y + 10), (x + 50, y + 8), (x + 170, y + 20),
                     (x + 30, y + 44), (x + 160, y + 44)):
        d.ellipse([sx0 - 1, sy0 - 1, sx0 + 1, sy0 + 1], fill=WHITE)
    # Earth arc as a dome that fits the 56 px art (a full circle would
    # spill onto the headline; Pillow does not clip).
    d.chord([x + 30, y + 28, x + 157, y + 84], 180, 360,
            fill=(62, 124, 166))
    d.rectangle([x + 80, y + 14, x + 106, y + 30], fill=(138, 143, 152))
    d.rectangle([x + 58, y + 18, x + 80, y + 26], fill=(110, 115, 124))
    d.rectangle([x + 106, y + 18, x + 128, y + 26], fill=(110, 115, 124))
    d.polygon([(x + 93, y + 14), (x + 88, y + 4), (x + 98, y + 4)],
              fill=(138, 143, 152))
    for sx0 in range(128, 146, 6):  # dashed red threat line
        d.line([x + sx0, y + 12, x + sx0 + 3, y + 11], fill=RED, width=2)
    d.rectangle([x + 148, y + 8, x + 156, y + 14], fill=(110, 115, 124))
    d.rectangle([x + 142, y + 10, x + 148, y + 12], fill=(110, 115, 124))


SCENES = {
    "kyiv": scene_kyiv, "train": scene_train, "chart": scene_chart,
    "riyadh": scene_riyadh, "gaza": scene_gaza, "boat": scene_boat,
    "court": scene_court, "clipper": scene_clipper, "papua": scene_papua,
    "california": scene_california, "nvidia": scene_nvidia,
    "ebola": scene_ebola, "space": scene_space,
}

# ------------------------------------------------------------------- map ---
# Schematic equirectangular world map, art area [32,740,392,908].
CONTINENTS = [
    [(48, 758), (95, 752), (140, 758), (150, 782), (128, 798),
     (105, 812), (82, 828), (62, 812), (45, 785)],          # N. America
    [(118, 830), (142, 826), (158, 842), (148, 872), (132, 892),
     (120, 868)],                                            # S. America
    [(185, 782), (225, 776), (248, 790), (242, 822), (222, 848),
     (205, 842), (188, 812)],                                # Africa
    [(250, 756), (330, 748), (378, 758), (384, 782), (350, 796),
     (315, 802), (285, 792), (258, 782)],                    # Eurasia
    [(318, 852), (348, 848), (362, 858), (348, 872), (322, 868)],  # Australia
]
# (num, true_x, true_y, dx, dy) — dx/dy offset the drawn pin from its
# true position (leader line drawn); D3: pin 5 uses (-14,+10).
PINS = [
    (1, 243, 777, 0, 0), (2, 328, 787, 0, 0), (4, 258, 801, 0, 0),
    (5, 246, 795, -14, 10), (6, 196, 807, 0, 0), (7, 339, 789, 12, 12),
    (9, 352, 826, 0, 0), (10, 94, 792, 0, 0), (11, 135, 788, 0, 0),
    (12, 242, 822, -12, 12), (13, 328, 787, 16, -12),
]


def draw_map(d):
    d.rectangle([32, 740, 392, 908], fill=MAP_OCEAN)
    for poly in CONTINENTS:
        d.polygon(poly, fill=MAP_LAND, outline=MAP_OUTLINE)
    d.ellipse([243, 763, 249, 769], fill=MAP_LAND, outline=MAP_OUTLINE)
    for jx, jy in ((372, 776), (376, 784)):
        d.ellipse([jx - 2, jy - 2, jx + 2, jy + 2], fill=MAP_LAND,
                  outline=MAP_OUTLINE)
    for ix, iy in ((330, 838), (338, 840), (346, 838)):
        d.ellipse([ix - 2, iy - 2, ix + 2, iy + 2], fill=MAP_LAND,
                  outline=MAP_OUTLINE)
    # pin 8: gold star, top-left (space story); pin 3: thermometer,
    # top-right (global story) — no lat/lon pins for these.
    sx0, sy0 = 46, 750
    d.polygon([(sx0, sy0 - 7), (sx0 + 2, sy0 - 2), (sx0 + 7, sy0 - 2),
               (sx0 + 3, sy0 + 2), (sx0 + 4, sy0 + 7), (sx0, sy0 + 4),
               (sx0 - 4, sy0 + 7), (sx0 - 3, sy0 + 2), (sx0 - 7, sy0 - 2),
               (sx0 - 2, sy0 - 2)], fill=GOLD)
    d.text((58, 744), "8", font=fnt(SANS_B, 10), fill=RED)
    d.rectangle([374, 746, 378, 758], fill=RED)
    d.ellipse([371, 757, 381, 767], fill=RED)
    d.text((360, 744), "3", font=fnt(SANS_B, 10), fill=RED)
    pin_f = fnt(SANS_B, 10)
    for num, tx, ty, dx, dy in PINS:
        px, py = tx + dx, ty + dy
        if dx or dy:
            d.line([tx, ty, px, py], fill=WHITE, width=1)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=WHITE, width=1)
        t = str(num)
        d.text((px - d.textlength(t, font=pin_f) / 2, py - 6), t,
               font=pin_f, fill=WHITE)


# ------------------------------------------------------------------ draw ---
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# ---- masthead ----
d.rectangle([0, 0, W, 96], fill=NAVY)
_title = "THE WORLD IN ONE DAY"
_tw = d.textlength(_title, font=fnt(SERIF_B, 50))
assert _tw <= 976, f"masthead too wide: {_tw:.0f}px"
d.text((24, 8), _title, font=fnt(SERIF_B, 50), fill=WHITE)
d.text((24, 62), "THURSDAY, 3 DECEMBER 2026", font=fnt(SANS_B, 22),
       fill=GOLD_TXT)
_lab = "DRAWN SCENES, NOT PHOTOS"
_lw = d.textlength(_lab, font=fnt(SANS_B, 14))
assert 1000 - _lw > 24 + 373, "masthead label collides with date line"
d.text((1000 - _lw, 66), _lab, font=fnt(SANS_B, 14), fill=WHITE)
d.rectangle([0, 92, W, 96], fill=GOLD)

# ---- subhead ----
_sub_w = d.textlength(SUBTITLE, font=fnt(SANS_B, 17))
assert _sub_w <= 976, f"subhead too wide: {_sub_w:.0f}px"
d.text((24, 100), SUBTITLE, font=fnt(SANS_B, 17), fill=INK)

# ---- numbers strip (D2: 120-176) ----
d.rectangle([24, 120, 1000, 176], fill=NAVY)
d.text((32, 123), "THURSDAY IN NUMBERS", font=fnt(SANS_B, 13),
       fill=GOLD_TXT)
for _i, (_fig, _lab2) in enumerate(NUMBERS):
    _cx = 24 + _i * 195
    _fw = d.textlength(_fig, font=fnt(SANS_B, 28))
    assert _fw <= 187, f"number {_fig!r} too wide: {_fw:.0f}px"
    d.text((_cx + 4, 137), _fig, font=fnt(SANS_B, 28), fill=WHITE)
    _lw2 = d.textlength(_lab2, font=fnt(SANS_B, 11))
    assert _lw2 <= 187, f"number label {_lab2!r} too wide: {_lw2:.0f}px"
    d.text((_cx + 4, 164), _lab2, font=fnt(SANS_B, 11), fill=GOLD_TXT)

# ---- UTC timeline strip (D2: 176-200) ----
d.rectangle([24, 176, 1000, 200], fill=WHITE)
d.line([24, 176, 1000, 176], fill=HAIRLINE, width=1)
d.line([24, 199, 1000, 199], fill=HAIRLINE, width=1)
_tx, _ty = 24, 182
_sep = " \u2192 "
for _i, (_time, _label) in enumerate(TIMELINE):
    if _i:
        _sw = d.textlength(_sep, font=fnt(SANS_B, 13))
        d.text((_tx, _ty), _sep, font=fnt(SANS_B, 13), fill=NAVY)
        _tx += _sw
    _tw2 = d.textlength(_time, font=fnt(SANS_B, 13))
    d.text((_tx, _ty), _time, font=fnt(SANS_B, 13), fill=RED)
    _tx += _tw2 + 4
    _lw3 = d.textlength(_label, font=fnt(SANS, 13))
    d.text((_tx, _ty), _label, font=fnt(SANS, 13), fill=INK)
    _tx += _lw3
assert _tx <= 1000, f"timeline too wide: ends x{_tx}"
print(f"timeline ends x{_tx} (limit 1000)")

# ---- hero row ----
for _i, (_num, _acc, _pill, _pfill, _badge, _scene, _head, _deck,
         _dsrc, _why, _reg) in enumerate(HEROES):
    hx, hy = 24 + _i * 329, 202
    SCENES[_scene](d, hx, hy)
    d.rectangle([hx, hy, hx + 317, hy + 140], outline=CARD_OUTLINE, width=1)
    if _badge:
        _bw = badge(d, hx + 8, hy + 8, _badge, fnt(SANS_B, 12))
        assert _bw <= 300, f"hero {_num} badge too wide"
    _pw = pill(d, hx + 317 - 6, hy + 6, _pill, fnt(SANS_B, 11), _pfill, 6)
    assert _pw <= 300, f"hero {_num} pill too wide"
    num_bug(d, hx + 17, hy + 169, 17, _num, _acc, fnt(SANS_B, 22))
    _hl = wrap(d, _head, fnt(SERIF_B, 27), 273)
    assert len(_hl) <= 2, f"hero {_num} headline {len(_hl)} lines"
    _yy = hy + 146
    for _line in _hl:
        _w = d.textlength(_line, font=fnt(SERIF_B, 27))
        assert _w <= 273, f"hero {_num} headline too wide: {_line!r}"
        d.text((hx + 44, _yy), _line, font=fnt(SERIF_B, 27), fill=INK)
        _yy += 29
    _dw = d.textlength(_deck, font=fnt(SANS, 14))
    _sw2 = d.textlength(" \u2014 " + _dsrc, font=fnt(SANS_B, 14))
    assert _dw + _sw2 <= 317, f"hero {_num} deck too wide: {_dw + _sw2:.0f}px"
    d.text((hx, hy + 206), _deck, font=fnt(SANS, 14), fill=GREY)
    d.text((hx + _dw, hy + 206), " \u2014 " + _dsrc, font=fnt(SANS_B, 14),
           fill=_acc)
    _ww = d.textlength(_why, font=fnt(SANS_B, 13))
    assert _ww <= 317, f"hero {_num} WHY too wide: {_ww:.0f}px"
    d.text((hx, hy + 222), _why, font=fnt(SANS_B, 13), fill=_acc)
    print(f"hero {_num}: headline {len(_hl)} lines, deck {_dw + _sw2:.0f}px")

# ---- small-card grid (D1: numeral in art, headline full width) ----
for _i, (_num, _acc, _pill, _pfill, _scene, _head, _deck, _src,
         _badge, _reg) in enumerate(SMALLS):
    cx = 24 + (_i % 5) * 197
    cy = 450 + (_i // 5) * 132
    d.rectangle([cx, cy, cx + 187, cy + 124], fill=WHITE,
                outline=CARD_OUTLINE, width=1)
    d.rectangle([cx, cy, cx + 187, cy + 4], fill=_acc)
    SCENES[_scene](d, cx, cy + 4)
    d.rectangle([cx, cy + 4, cx + 187, cy + 60], outline=CARD_OUTLINE,
                width=1)
    num_bug(d, cx + 16, cy + 20, 11, _num, _acc, fnt(SANS_B, 12))
    _pw = pill(d, cx + 187 - 4, cy + 8, _pill, fnt(SANS_B, 9), _pfill, 4)
    assert _pw <= 179, f"card {_num} pill too wide"
    if _badge:
        _bw = badge(d, cx + 187 - 8 - 63, cy + 32, _badge,
                    fnt(SANS_B, 12))
        assert _bw <= 70, f"card {_num} badge too wide"
    _hl = wrap(d, _head, fnt(SERIF_B, 18), 179)
    assert len(_hl) <= 2, f"card {_num} headline {len(_hl)} lines"
    _yy = cy + 60
    for _line in _hl:
        _w = d.textlength(_line, font=fnt(SERIF_B, 18))
        assert _w <= 179, f"card {_num} headline too wide: {_line!r}"
        d.text((cx + 4, _yy), _line, font=fnt(SERIF_B, 18), fill=INK)
        _yy += 20
    _dw = d.textlength(_deck, font=fnt(SANS, 12))
    assert _dw <= 179, f"card {_num} deck too wide: {_dw:.0f}px"
    d.text((cx + 4, cy + 101), _deck, font=fnt(SANS, 12), fill=GREY)
    _sw3 = d.textlength(_src, font=fnt(SANS_B, 10))
    assert _sw3 <= 179, f"card {_num} source too wide: {_sw3:.0f}px"
    d.text((cx + 4, cy + 113), _src, font=fnt(SANS_B, 10), fill=_acc)
    print(f"card {_num}: headline {len(_hl)} lines, deck {_dw:.0f}px")

# ---- map + tail ----
d.rectangle([24, 714, 400, 938], fill=WHITE, outline=CARD_OUTLINE, width=1)
_mtw = d.textlength(MAP_TITLE, font=fnt(SANS_B, 13))
assert _mtw <= 360, f"map title too wide: {_mtw:.0f}px"
d.text((32, 720), MAP_TITLE, font=fnt(SANS_B, 13), fill=NAVY)
draw_map(d)
for _ly, _lt in ((912, MAP_LEGEND1), (924, MAP_LEGEND2)):
    _lw4 = d.textlength(_lt, font=fnt(SANS, 10))
    assert _lw4 <= 360, f"map legend too wide: {_lt!r} {_lw4:.0f}px"
    d.text((32, _ly), _lt, font=fnt(SANS, 10), fill=MUTED)

d.rectangle([412, 714, 1000, 938], fill=WHITE, outline=CARD_OUTLINE,
            width=1)
_ttw = d.textlength(TAIL_TITLE, font=fnt(SANS_B, 13))
assert _ttw <= 570, f"tail title too wide: {_ttw:.0f}px"
d.text((420, 720), TAIL_TITLE, font=fnt(SANS_B, 13), fill=NAVY)
for _idx, (_n, _tag, _txt, _reg) in enumerate(TAIL):
    _tx0 = 420 + (_idx // 10) * 292
    _ty0 = 742 + (_idx % 10) * 18
    _num_s = f"{_n}. "
    _tag_s = f"{_tag} \u2014 "
    _nw = d.textlength(_num_s, font=fnt(SANS_B, 12))
    _gw = d.textlength(_tag_s, font=fnt(SANS_B, 12))
    _tw5 = d.textlength(_txt, font=fnt(SANS, 12))
    assert _nw + _gw + _tw5 <= 276, \
        f"tail {_n} too wide: {_nw + _gw + _tw5:.0f}px"
    d.text((_tx0, _ty0), _num_s, font=fnt(SANS_B, 12),
           fill=REGION_COLOUR[_reg])
    d.text((_tx0 + _nw, _ty0), _tag_s, font=fnt(SANS_B, 12), fill=INK)
    d.text((_tx0 + _nw + _gw, _ty0), _txt, font=fnt(SANS, 12), fill=GREY)

# ---- NOT-3-DECEMBER box ----
d.rectangle([24, 946, 1000, 988], fill=WHITE, outline=RED, width=2)
_n1w = (d.textlength(NOT1_LABEL, font=fnt(SANS_B, 13))
        + d.textlength(NOT1_REST, font=fnt(SANS, 13)))
assert _n1w <= 960, f"NOT box line 1 too wide: {_n1w:.0f}px"
d.text((32, 952), NOT1_LABEL, font=fnt(SANS_B, 13), fill=RED)
d.text((32 + d.textlength(NOT1_LABEL, font=fnt(SANS_B, 13)), 952),
       NOT1_REST, font=fnt(SANS, 13), fill=INK)
_n2w = d.textlength(NOT2, font=fnt(SANS, 12))
assert _n2w <= 960, f"NOT box line 2 too wide: {_n2w:.0f}px"
d.text((32, 970), NOT2, font=fnt(SANS, 12), fill=DATE_GREY)

# ---- credit ----
_cw = d.textlength(CREDIT, font=fnt(SANS, 11))
assert _cw <= 976, f"credit too wide: {_cw:.0f}px"
d.text((24, 996), CREDIT, font=fnt(SANS, 11), fill=DATE_GREY)

img.save("entry.png", optimize=True)
print(f"saved entry.png {img.size}, stories={TOTAL_STORIES}, "
      f"regions={len(REGIONS)}")
