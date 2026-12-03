#!/usr/bin/env python3
"""Draw entry.png v3: a one-page newspaper front page summing up world news
of Thursday 3 December 2026, illustration-led (evolved newspaper):
3 large hero scenes + 10 small scenes, numbers strip, UTC timeline,
pinned world map, numbered tail (31 stories), NOT-3-DECEMBER box.

Every fact comes from SOURCES.md (verified 3 Dec 2026; re-verified
~21:50 WIB 3 Dec 2026; corrections applied in v3 — see SOURCES.md).
No fact was invented. Run: python3 draw_entry.py
-> writes entry.png (1024x1024, < 1 MiB). Deterministic: fixed text, fonts,
colours and layout, no timestamps, no network, no randomness.

Layout per analysis/LAYOUT-SPEC-V3.md, with recorded deviations (see
DEVIATIONS in this header; each is also flagged where it occurs).
v2 deviations D1-D10 are retained below (v3 supersedes D6 and D7's
strip wording where noted); v3 adds D11-D29.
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
    (v3: strip keeps 120-176; figures 32 pt at y133, labels 11 pt at
    y163 — label ink bottom 173 <= 175, measured.)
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
    SOURCES.md. (v3: hero headlines are title-case 30 pt per D12;
    "HUANG FACES SENATE" is RETAINED in v3 per the D16 fallback —
    see D23.)
 D6 Timeline has 5 events: the spec's drop order (drop 7, then 3) was
    applied because 6 terse events measure 1151 px > 976 px at 13 pt.
    (v3 SUPERSEDED: 6 events at 12 pt Liberation, see D23.)
 D7 Numbers strip figure 5 is "$95.53 Brent" (BRENT CRUDE PER BARREL),
    not the spec's 160 yen per dollar. Brent $95.53 is the Thu 3 Dec
    02:05 GMT figure; the yen 161.47 peak was Wed 2 Dec. The yen is
    kept as tail item 24 ("Yen passes 160 per dollar"). (v3: the 6th
    figure is 17 / KILLED IN PAPUA per D14; Brent stays figure 6.)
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
 D11 Masthead date is DejaVu Serif Bold 60 pt, not Liberation. Liberation
     Serif Bold at 54 pt spans only 633.5 px; DejaVu 60 pt spans 924.5 px
     (95% of width), inside the analyst's ~54-60 pt band, and is the
     existing masthead font.
 D12 Hero headlines are title-case, not all-caps. Winners' headlines are
     title-case; title case reads as word shapes at 300 px; it also lets
     hero 1 fit one line at 30 pt (264.2 px). Small headlines stay caps.
 D13 Timeline is 6 events at 13 pt Liberation, not 14 pt. 6 events at
     14 pt end x1052.8-1113.0 (> 1000); at 13 pt with the "WED 2 DEC"
     time label they end x981.2. (v3: 12 pt, see D23.)
 D14 Numbers strip has 6 figures (not 5), columns 162 px, labels 11 pt;
     date tags dropped. 6th figure is the v2 spec's own fallback
     (17 / Papua). "BRENT CRUDE PER BARREL" is 168.7 px at 12 pt >
     the 162 px column; 154.6 px at 11 pt. Tags dropped per spec s5.
 D15 Buffett moved from tail 21 to the NOT box only; total 32 -> 31;
     tail 22-32 renumbered 21-31; tail title "18 MORE". Loss call quoted
     the Buffett tail listing verbatim; winners quarantine 1-Dec deaths
     to the NOT box; 31 is in the winning band (ranks 1, 2, 18).
 D16 Nvidia updated to post-hearing ("HUANG TESTIFIES TO SENATE",
     CONFIRMED pill, timeline "Huang testified", NOT-box line 3).
     Spec s13.2 — hearing happened (One Turn past tense + WSJ live
     coverage); "FACES/PREVIEW" would read as wrong on 4-5 Dec.
     **NOT APPLIED in this build — see D23 (mandatory fallback).**
 D17 Tail 26 reworded to "Heatwave; 40 °C forecast". 40 °C was a
     forecast, not the observed Thu peak (39 °C).
 D18 Number bugs uniform RED on all 13 scenes (was accent rotation).
     Analyst: winners use uniform red bugs; more scannable at thumbnail;
     matches red map pins. Accents survive in outlines/bars/sources.
 D19 WHY lines restyled "WHY IT MATTERS — <text>" (red bold label +
     ink regular text). Winner standardisation (ranks 2, 5, 6, 18).
 D20 NOT box is 3 lines, 54 px tall [24,944,1000,998]; credit moves
     to y1004. Winners' handoff phrasing needs a third line (Kyiv +
     Kim handoffs, 660.5 px); 2 lines cannot hold it.
 D21 Hero 2 deck/WHY swapped (deck = tour fact, WHY = 44-year first).
     Under the "WHY IT MATTERS" format the WHY must be a reason; v2's
     WHY duplicated the new deck. Both wordings verified.
 D22 "TO PYONGYANG" text inside hero-2 art (exception to the no-text-
     in-art rule). Analyst's explicit recommendation (ranks 2, 18);
     a destination label, not a quoted fact.
 D23 MANDATORY FALLBACK (spec s13.2): the post-hearing Nvidia wording
     (D16) could NOT be confirmed at build time (3 Dec ~22:05 WIB;
     hearing 10:00 ET = 22:00 WIB, just begun). Three web searches
     returned only pre-hearing coverage ("scheduled to testify",
     "is set to testify", "plans to tell"; WSJ live-coverage cards
     pre-hearing; the only past-tense "testified" hits refer to Tue's
     closed-door House session). So v3 keeps the v2 wording verbatim:
     card 11 "HUANG FACES SENATE" + PREVIEW pill, timeline "Huang
     hearing (scheduled)", NOT-box line 3 as v2 ("Nvidia hearing is
     Thu 3 Dec, 10:00 Washington — a preview, not an outcome.").
     Consequence: the 6-event timeline with the longer fallback label
     measures 1051.5 px at 13 pt (> 1000), so the timeline is set at
     **12 pt Liberation** (ends x974.0, measured) — the only size
     change forced by the fallback. No Teter line anywhere.
 D24 Hero 3 WHY ink bottom is hy+243 (445 abs.), 4 px past the spec's
     hy+239 assert. The spec's own fallback geometry (headline 29 pt,
     WHY y hy+226) still measures hy+241, so the assert is
     unachievable at 13 pt; kept the spec geometry (deck hy+214,
     WHY hy+228) — no overlap (deck ink bottom = WHY ink top = 432;
     WHY ink bottom 445 is 5 px clear of the small-card row at 450).
 D25 Masthead gold rule is drawn BEFORE the date text (not after, as
     in v2). The 60 pt date's "y" descender reaches y98, crossing the
     gold rule band (92-96); drawn after the text the rule would
     strike through the descender. Rule-first leaves the white
     descender legible over the gold band.
 D26 NOT-box lines sit at y949/966/983 (spec: 950/967/984). Line 3's
     "p" descender ("preview") reaches y999 at the spec y, 1 px past
     the box bottom (998) and across the 2 px red border; 1 px up
     keeps all ink inside the box.
 D27 Subhead sits at y99 (spec: y100). At 18 pt Liberation the
     subhead's "y" descender ("Kyiv") reaches y121 at the spec y,
     1 px into the numbers strip (top 120), which is drawn after the
     subhead and would clip it; 1 px up keeps it clear.
 D28 Kyiv hero drones moved to (x+108,y+20,s6), (x+152,y+12,s5),
     (x+200,y+16,s6). The spec's (x+40,y+22) and (x+90,y+14) drones
     sit under the "25 KILLED" badge (spans x+8..85, y+8..33), which
     is drawn after the art and would hide them.
 D29 Clipper trajectory arcs redrawn inside the art box (bbox
     [x+30,y+2,x+170,y+66], angles 200-260 and 280-340). v2's arc
     bboxes extended 19 px above the card and scratched white pixels
     across hero 3's WHY line (verified in v2 entry.png: 74 pure-white
     px at y435-449, x~912-948). The Earth crescent and cloud arc are
     unchanged in spirit, now fully inside the box per spec s9.5.
 D30 Numbers-strip label assert is <= 158 px, not the spec's <= 154 px.
     The spec's own measurement for "BRENT CRUDE PER BARREL" is
     154.6 px, which already exceeds its 154 px assert; the column is
     162 px wide and the label starts at cx+4, so 154.6 px ends at
     cx+158.6, inside the column with 3.4 px spare. Figures stay
     <= 154 px.

Date discipline: Kyiv strikes Wed 2 Dec (toll "at least 25 across
Ukraine", BBC; Kyiv itself 9-10, Kharkiv bus station 6); Epstein bill
Senate Wed 2 Dec / House 419-4 Tue 1 Dec (NOT-3-DEC box only);
November 2.05 degC first reported Dec 2 (labelled); Mauritania 224
(Dec 1, local official via BBC, conflicting lower counts); Gaza
20,000+ tents (Gaza Government Media Office, storm Dec 2, updated
Dec 3); Kim Keon Hee 5-year term upheld Thu 3 Dec (total now 9 incl.
a separate 4-year term for stock manipulation + Unification Church
bribery only — illegal-polling charge acquitted); Europa Clipper
flyby Thu 3 Dec 20:14 UTC; Nvidia hearing is a preview ("faces",
no outcome) per D23; Buffett died Tue 1 Dec (NOT box only, never
in the tail). DO NOT USE: "Kyiv 24 dead", "Michael Caine died 1 Dec",
"Estonia border shut 1 Dec".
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
# Liberation throughout (spec s2.1); DejaVu Serif Bold kept for the
# masthead date only (D11). Fail loudly if any font file is missing.
LIB_SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
LIB_SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
LIB_SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
for _fp in (SERIF_B, LIB_SERIF_B, LIB_SANS_B, LIB_SANS):
    with open(_fp, "rb") as _fh:
        _fh.read(1)  # fail loudly if a font file is missing/unreadable
SANS_B = LIB_SANS_B
SANS = LIB_SANS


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
# Hero: num, accent, pill, pill_fill, badge, art fn, kicker, headline,
# deck, deck source (bold accent, trailing), WHY text (rendered as
# "WHY IT MATTERS — <text>"), region. Headlines title-case 30 pt (D12);
# hero 2 deck/WHY swapped per D21.
HEROES = [
    (1, RED, "CONFIRMED", GREEN, "25 KILLED", "kyiv",
     "EUROPE \u00b7 WAR", "Russia strikes kill 25",
     "Across Ukraine; six at bus station.", "BBC",
     "Long-range strikes escalate.", "Europe"),
    (2, GREEN, "CONFIRMED", GREEN, "FIRST IN 44 YEARS", "train",
     "EAST ASIA \u00b7 DIPLOMACY", "Kim goes home from China",
     "Kim toured Tianjin, left by train.", "Reuters",
     "Historic first in 44 years.", "East Asia"),
    (3, BLUE, "CONFIRMED", GREEN, None, "chart",
     "GLOBAL \u00b7 CLIMATE", "First month above 2 \u00b0C",
     "Hottest November ever.", "Copernicus",
     "First month above 2 \u00b0C (Dec 2).", "Global/Space"),
]

# Small card: num, accent, pill, pill_fill, art fn, headline, deck,
# source, art badge (or None), region. Accent rotation per spec s2.6.
SMALLS = [
    (4, RED, "CONFIRMED", GREEN, "riyadh",
     "DEBRIS HITS RIYADH TOWER", "Four hurt as missile downed.",
     "REUTERS \u00b7 ONE TURN", "4 HURT", "Middle East"),
    (5, BLUE, "REPORTED", BLUE, "gaza",
     "GAZA TENTS FLOODED", "20,000+ tents flooded.",
     "GAZA MEDIA OFFICE \u00b7 REUTERS", "20,000+", "Middle East"),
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
    # Card 11: D23 mandatory fallback — v2 wording kept verbatim
    # ("HUANG FACES SENATE", PREVIEW); D16 post-hearing wording was
    # not confirmable at build time.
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

# 6 figures, no date tags (D14). Order kept; 6th is the v2 spec's own
# fallback figure (17 / Papua).
NUMBERS = [
    ("25", "KILLED IN UKRAINE"),
    ("224", "FEARED DEAD AT SEA"),
    ("+2.05 \u00b0C", "NOVEMBER OVER 2 \u00b0C"),
    ("20,000+", "GAZA TENTS FLOODED"),
    ("17", "KILLED IN PAPUA"),
    ("$95.53", "BRENT CRUDE PER BARREL"),
]

# Timeline: 6 events at 12 pt Liberation (D23 — the D16 fallback label
# "Huang hearing (scheduled)" measures 1051.5 px at 13 pt; at 12 pt
# the strip ends x974.0). "claimed" is mandatory (Russian claim, not
# independently confirmed); do NOT adopt One Turn's reversed attribution.
TIMELINE = [
    ("WED 2 DEC", "Kyiv strikes"),
    ("01:59 AST", "Riyadh hit"),
    ("OVERNIGHT", "918 drones claimed"),
    ("10:00 EST", "Huang hearing (scheduled)"),
    ("THURSDAY", "Kim home"),
    ("20:14 UTC", "Clipper"),
]

# Tail: num, tag, text (<= 9 words incl. tag), region.
# D15: Buffett (old tail 21) moved to the NOT box only; old 22-32
# renumbered 21-31. D17: tail 26 is "Heatwave; 40 °C forecast".
TAIL = [
    (14, "NATO", "Rubio warns war may spread", "Europe"),
    (15, "POPE", "Settler attacks 'racist'", "Middle East"),
    (16, "SUDAN", "UAE quits Quad; famine risk", "Africa"),
    (17, "KENYA", "Oil production begins", "Africa"),
    (18, "PNG", "Rejects Bougainville vote", "Oceania"),
    (19, "COURT", "Weighs AR-15 rifle bans", "North America"),
    (20, "INDIA", "Passes seats redraw bill", "South Asia"),
    (21, "MLB", "Locks out players; 2027 in doubt", "North America"),
    (22, "FORT HOOD", "Execution cleared", "North America"),
    (23, "OIL", "Oil high amid Hormuz tensions", "Middle East"),
    (24, "YEN", "Yen passes 160 per dollar", "East Asia"),
    (25, "KYIV MALL", "Kyiv mall strike kills 4", "Europe"),
    (26, "AUSTRALIA", "Heatwave; 40 \u00b0C forecast", "Oceania"),
    (27, "ICC", "Ressa ends Duterte testimony", "Southeast Asia"),
    (28, "EL SALVADOR", "500+ face mass trial", "North America"),
    (29, "SYRIA", "Ex-general sent to France", "Middle East"),
    (30, "BOLIVIA", "Ex-general jailed 15 years", "South America"),
    (31, "LEBANON", "UN: war crimes (Dec 1)", "Middle East"),
]

REGION_COLOUR = {
    "Europe": RED, "Middle East": BLUE, "East Asia": GREEN,
    "Southeast Asia": PURPLE, "South Asia": AMBER, "Africa": TEAL,
    "North America": NAVY, "Oceania": (176, 84, 12),
    "South America": BROWN, "Global/Space": DATE_GREY,
}

TOTAL_STORIES = len(HEROES) + len(SMALLS) + len(TAIL)
REGIONS = sorted({r for _h in HEROES for r in [_h[11]]}
                 | {r for _s in SMALLS for r in [_s[9]]}
                 | {r for _t in TAIL for r in [_t[3]]})
SUBTITLE = (f"{TOTAL_STORIES} stories \u00b7 {len(REGIONS)} regions "
            "\u2014 Kyiv counts the dead, Kim heads home, "
            "November breaks 2 \u00b0C")
# NOT box, 3 lines (D20). Line 3 is the D23 fallback wording (v2 preview).
NOT1_LABEL = "NOT 3 DECEMBER \u2014 "
NOT1_REST = ("Buffett died Tue 1 Dec \u00b7 Epstein bill: Senate Wed 2 Dec, "
             "House 419-4 Tue 1 Dec")
NOT2 = ("Kyiv was struck Wed 2 Dec \u2014 today, Kyiv counts the dead. "
        "\u00b7 Kim arrived Beijing Mon 1 Dec \u2014 the visit ends today.")
NOT3 = ("Nvidia hearing is Thu 3 Dec, 10:00 Washington \u2014 a preview, "
        "not an outcome.")
CREDIT = ("Sources: BBC, CNN, Reuters, The Guardian, AP, RFI, NASA JPL, "
          "Copernicus, EarthSky, One Turn \u2014 3 Dec 2026. Drawn scenes, "
          "not photos. Original artwork.")
MAP_TITLE = "WHERE IT HAPPENED \u2014 13 STORIES PINNED"
TAIL_TITLE = "ALSO ON 3 DECEMBER \u2014 18 MORE"
MAP_LEGEND1 = "Red pin = featured story \u00b7 star = space \u00b7 thermometer = global"
MAP_LEGEND2 = "Green = confirmed \u00b7 Blue = reported \u00b7 Purple = preview"

# Refuse to render while any placeholder remains.
_ALL_STRINGS = (
    [SUBTITLE, NOT1_LABEL, NOT1_REST, NOT2, NOT3, CREDIT, MAP_TITLE,
     TAIL_TITLE, MAP_LEGEND1, MAP_LEGEND2]
    + [s for _n in NUMBERS for s in _n]
    + [s for _t in TIMELINE for s in _t]
    + [s for _h in HEROES for s in (_h[2], _h[4] or "", _h[6], _h[7],
                                     _h[8], _h[9], _h[10])]
    + [s for _s in SMALLS for s in (_s[2], _s[5], _s[6], _s[7], _s[8] or "")]
    + [f"{_n}. {_tag} \u2014 {_txt}" for _n, _tag, _txt, _r in TAIL])
for _s in _ALL_STRINGS:
    assert "[VERIFY]" not in _s, f"unresolved placeholder: {_s!r}"
assert TOTAL_STORIES == 31, f"story total {TOTAL_STORIES} != 31"
assert len(REGIONS) == 10, f"region count {len(REGIONS)} != 10: {REGIONS}"
for _n, _tag, _txt, _r in TAIL:
    assert len((_tag + " " + _txt).split()) <= 9, f"tail {_n} too long"

# ---------------------------------------------------------------- scenes --
# Pillow primitives only. Each scene draws inside (x, y, x+w, y+h):
# heroes 317x140, small cards 187x56. One dominant shape + one accent.

def scene_kyiv(d, x, y):
    # Redrawn per spec s8.1: dark night cityscape, lit windows, opera
    # house, flag, orange blast, smoke, drones (D28: drones moved clear
    # of the badge, which is drawn after the art).
    d.rectangle([x, y, x + 317, y + 140], fill=(14, 22, 38))
    # distant skyline, back row (dark slate)
    d.rectangle([x + 8, y + 70, x + 52, y + 140], fill=(35, 46, 61))
    d.rectangle([x + 210, y + 58, x + 258, y + 140], fill=(35, 46, 61))
    d.rectangle([x + 262, y + 78, x + 310, y + 140], fill=(35, 46, 61))
    for bx0, by0 in ((x + 8, y + 70), (x + 210, y + 58),
                     (x + 262, y + 78)):
        for wx in (bx0 + 8, bx0 + 22):
            for wy in (by0 + 10, by0 + 26, by0 + 42):
                d.rectangle([wx, wy, wx + 6, wy + 8], fill=GOLD_TXT)
    # opera house, mid-ground centre-left
    d.rectangle([x + 58, y + 62, x + 196, y + 140], fill=CREAM)
    d.polygon([(x + 58, y + 62), (x + 196, y + 62), (x + 127, y + 40)],
              fill=(201, 185, 143))
    for cx0 in (x + 72, x + 102, x + 132, x + 162):
        d.rectangle([cx0, y + 68, cx0 + 10, y + 140], fill=(201, 185, 143))
    for ax in (x + 92, x + 127, x + 162):
        d.ellipse([ax - 10, y + 74, ax + 10, y + 92], fill=GOLD_TXT)
        d.rectangle([ax - 10, y + 83, ax + 10, y + 112], fill=GOLD_TXT)
    d.rectangle([x + 118, y + 120, x + 136, y + 140], fill=(60, 50, 40))
    # Ukrainian flag on the pediment
    d.line([x + 127, y + 22, x + 129, y + 40], fill=NAVY, width=2)
    d.rectangle([x + 129, y + 22, x + 153, y + 27], fill=(27, 77, 146))
    d.rectangle([x + 129, y + 27, x + 153, y + 32], fill=GOLD_TXT)
    # explosion, right-centre, in front of bldg B (~2x v2's flame)
    d.ellipse([x + 228, y + 88, x + 300, y + 132], fill=FIRE)
    d.ellipse([x + 242, y + 98, x + 292, y + 128], fill=RED)
    d.polygon([(x + 252, y + 104), (x + 262, y + 72), (x + 272, y + 104)],
              fill=FIRE)
    d.polygon([(x + 266, y + 106), (x + 274, y + 82), (x + 282, y + 106)],
              fill=RED)
    for ex0, ey0 in ((x + 238, y + 70), (x + 258, y + 58),
                     (x + 278, y + 64), (x + 292, y + 78)):
        d.ellipse([ex0 - 3, ey0 - 3, ex0 + 3, ey0 + 3], fill=FIRE)
    # smoke, stacked up-left from the blast
    d.ellipse([x + 236, y + 52, x + 262, y + 72], fill=(138, 143, 152))
    d.ellipse([x + 248, y + 34, x + 270, y + 52], fill=(138, 143, 152))
    d.ellipse([x + 260, y + 18, x + 278, y + 34], fill=(138, 143, 152))
    # drones (3 px wing lines)
    for dx0, dy0, s in ((x + 108, y + 20, 6), (x + 152, y + 12, 5),
                        (x + 200, y + 16, 6)):
        d.polygon([(dx0, dy0 - s), (dx0 + s, dy0), (dx0, dy0 + s),
                   (dx0 - s, dy0)], fill=(10, 10, 10))
        d.line([dx0 - s - 4, dy0, dx0 + s + 4, dy0], fill=(10, 10, 10),
               width=3)


def scene_train(d, x, y):
    # Redrawn per spec s8.2: mountains + DPRK flag + "TO PYONGYANG"
    # station sign (D22) + speed lines. v2's half-cropped station arch
    # is removed. Train geometry unchanged.
    d.rectangle([x, y, x + 317, y + 70], fill=(232, 163, 61))
    d.rectangle([x, y + 70, x + 317, y + 118], fill=(242, 201, 107))
    # mountains behind the train, with snowcaps
    d.polygon([(x, y + 118), (x + 70, y + 62), (x + 140, y + 118)],
              fill=SLATE)
    d.polygon([(x + 110, y + 118), (x + 200, y + 52), (x + 300, y + 118)],
              fill=(58, 71, 86))
    d.polygon([(x + 58, y + 74), (x + 70, y + 62), (x + 82, y + 74)],
              fill=WHITE)
    d.polygon([(x + 188, y + 64), (x + 200, y + 52), (x + 212, y + 64)],
              fill=WHITE)
    # DPRK flag (simplified, flat)
    d.line([x + 180, y + 18, x + 182, y + 62], fill=NAVY, width=2)
    d.rectangle([x + 182, y + 18, x + 208, y + 32], fill=RED)
    d.rectangle([x + 182, y + 23, x + 208, y + 26], fill=WHITE)
    d.rectangle([x + 182, y + 28, x + 208, y + 32], fill=BLUE)
    sx0, sy0 = x + 195, y + 21
    d.polygon([(sx0, sy0 - 3), (sx0 + 1, sy0 - 1), (sx0 + 3, sy0 - 1),
               (sx0 + 1, sy0 + 1), (sx0 + 2, sy0 + 3), (sx0, sy0 + 2),
               (sx0 - 2, sy0 + 3), (sx0 - 1, sy0 + 1), (sx0 - 3, sy0 - 1),
               (sx0 - 1, sy0 - 1)], fill=WHITE)
    # station sign "TO PYONGYANG" (D22 — destination label, not a quote)
    d.line([x + 224, y + 48, x + 224, y + 62], fill=NAVY, width=2)
    d.line([x + 304, y + 48, x + 304, y + 62], fill=NAVY, width=2)
    d.rectangle([x + 216, y + 30, x + 312, y + 48], fill=WHITE,
                outline=NAVY, width=2)
    _sign = "TO PYONGYANG"
    _sw = d.textlength(_sign, font=fnt(SANS_B, 10))
    d.text((x + 264 - _sw / 2, y + 35), _sign, font=fnt(SANS_B, 10),
           fill=NAVY)
    # ground + tracks (2 px track lines are the one exception to the
    # >= 3 px rule — ground texture, not scene lines)
    d.rectangle([x, y + 118, x + 317, y + 140], fill=(58, 58, 58))
    d.line([x, y + 128, x + 317, y + 128], fill=WHITE, width=2)
    d.line([x, y + 134, x + 317, y + 134], fill=(150, 150, 150), width=2)
    for sx1 in (x + 30, x + 90, x + 150, x + 210, x + 270):
        d.line([sx1, y + 124, sx1, y + 138], fill=(150, 150, 150), width=2)
    # green train, side view (unchanged geometry)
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
    # speed lines trailing behind the train (moves right, toward the sign)
    for ly in (y + 70, y + 82, y + 94):
        d.line([x + 4, ly, x + 22, ly], fill=WHITE, width=3)


def scene_chart(d, x, y):
    # Upgraded per spec s8.3: wider bars, 3 px dashed 2 degC line,
    # 40 pt big number, subline "15 DAYS AT OR ABOVE 2 °C" (replaces
    # the duplicative "NOVEMBER ABOVE 2 °C").
    d.rectangle([x, y, x + 317, y + 140], fill=SKY_NIGHT)
    heights = [14, 18, 22, 26, 30, 34, 40, 46, 52, 60, 70, 86]
    for i, ht in enumerate(heights):
        bx0 = x + 14 + i * 24
        col = (62, 142, 138) if i < 8 else (FIRE if i < 10 else RED)
        d.rectangle([bx0, y + 126 - ht, bx0 + 18, y + 126], fill=col)
    for sx0 in range(14, 304, 12):  # dashed 2 degC line at y+60, 3 px
        d.line([x + sx0, y + 60, x + sx0 + 7, y + 60], fill=WHITE, width=3)
    d.text((x + 262, y + 44), "2 \u00b0C", font=fnt(SANS_B, 13), fill=WHITE)
    d.text((x + 14, y + 4), "+2.05 \u00b0C", font=fnt(SANS_B, 40), fill=WHITE)
    d.text((x + 14, y + 44), "15 DAYS AT OR ABOVE 2 \u00b0C",
           font=fnt(SANS_B, 13), fill=GOLD_TXT)
    d.text((x + 14, y + 128), "1990", font=fnt(SANS, 11),
           fill=(170, 170, 170))
    d.text((x + 272, y + 128), "2026", font=fnt(SANS, 11),
           fill=(170, 170, 170))


def scene_riyadh(d, x, y):
    # Refined per spec s9.1: 3 buildings + minaret, 8x8 windows, burst
    # on the tall tower, 3 px debris trail. Badge "4 HURT" is drawn
    # after the art (card loop) and overlays the lower-right building.
    d.rectangle([x, y, x + 187, y + 56], fill=SKY_NIGHT)
    d.rectangle([x + 8, y + 26, x + 38, y + 56], fill=(90, 106, 122))
    d.rectangle([x + 52, y + 6, x + 104, y + 56], fill=(110, 127, 146))
    d.rectangle([x + 112, y + 30, x + 142, y + 56], fill=(90, 106, 122))
    d.rectangle([x + 150, y + 18, x + 156, y + 56], fill=(110, 127, 146))
    d.ellipse([x + 148, y + 14, x + 158, y + 20], fill=(110, 127, 146))
    for wx in (x + 60, x + 80):
        for wy in (y + 12, y + 24, y + 36, y + 46):
            d.rectangle([wx, wy, wx + 8, wy + 8], fill=GOLD_TXT)
    for wx in (x + 14, x + 26):
        for wy in (y + 32, y + 44):
            d.rectangle([wx, wy, wx + 8, wy + 8], fill=GOLD_TXT)
    for wx in (x + 118, x + 130):
        for wy in (y + 36, y + 46):
            d.rectangle([wx, wy, wx + 8, wy + 8], fill=GOLD_TXT)
    d.ellipse([x + 70, y + 16, x + 92, y + 30], fill=FIRE)
    d.ellipse([x + 78, y + 10, x + 96, y + 24], fill=RED)
    d.polygon([(x + 80, y + 20), (x + 86, y + 6), (x + 92, y + 20)],
              fill=FIRE)
    d.ellipse([x + 78, y + 0, x + 94, y + 10], fill=(138, 143, 152))
    d.line([x + 180, y + 4, x + 92, y + 18], fill=WHITE, width=3)


def scene_gaza(d, x, y):
    # Redrawn per spec s9.2: cream-on-cream fixed — ochre tents with
    # dark outline, ground split sand/water so the tents stand IN
    # floodwater. Badge "20,000+" is drawn after the art (card loop).
    d.rectangle([x, y, x + 187, y + 22], fill=(138, 143, 152))
    for i in range(5):
        d.line([x + 20 + i * 30, y + 4, x + 16 + i * 30, y + 14],
               fill=WHITE, width=3)
    d.rectangle([x, y + 22, x + 187, y + 36], fill=CREAM)
    d.rectangle([x, y + 36, x + 187, y + 56], fill=(62, 124, 166))
    for wy in (y + 42, y + 49):
        d.line([x + 6, wy, x + 60, wy, x + 90, wy - 2, x + 130, wy,
                x + 181, wy], fill=WHITE, width=3)
    for tx0 in (x + 12, x + 72, x + 132):
        d.polygon([(tx0, y + 40), (tx0 + 20, y + 14), (tx0 + 40, y + 40)],
                  fill=(201, 168, 106), outline=(122, 90, 43), width=2)
        d.polygon([(tx0 + 16, y + 40), (tx0 + 20, y + 28),
                   (tx0 + 24, y + 40)], fill=(60, 50, 40))


def scene_boat(d, x, y):
    # Enlarged per spec s9.3: boat now 117 px wide (63% of the art),
    # 5 figures, 3 px waves and mast.
    d.rectangle([x, y, x + 187, y + 18], fill=(232, 163, 61))
    d.rectangle([x, y + 18, x + 187, y + 56], fill=(46, 90, 122))
    for wy in (y + 28, y + 44):
        d.line([x + 6, wy, x + 60, wy - 2, x + 120, wy, x + 181, wy - 2],
               fill=WHITE, width=3)
    d.polygon([(x + 35, y + 36), (x + 152, y + 28), (x + 144, y + 46),
               (x + 43, y + 48)], fill=(122, 74, 43))
    d.line([x + 95, y + 30, x + 95, y + 10], fill=(43, 43, 43), width=3)
    for fx0, fy0 in ((x + 60, y + 33), (x + 78, y + 32), (x + 95, y + 31),
                     (x + 112, y + 30), (x + 128, y + 30)):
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
    d.line([x + 96, y + 42, x + 112, y + 52], fill=(122, 74, 43), width=4)
    d.rectangle([x + 100, y + 50, x + 120, y + 56], fill=(43, 43, 43))


def scene_clipper(d, x, y):
    # Redrawn per spec s9.5: Earth crescent fully inside the art box
    # (v2's bled 18 px past the left edge), spacecraft enlarged to a
    # bus + solid solar panels + dish, trajectory arcs kept inside the
    # box (D29 — v2's arcs bled above the card onto hero 3's WHY line).
    d.rectangle([x, y, x + 187, y + 56], fill=(14, 22, 38))
    for sx0, sy0 in ((x + 60, y + 8), (x + 90, y + 6), (x + 150, y + 30),
                     (x + 170, y + 12), (x + 70, y + 48), (x + 120, y + 50),
                     (x + 40, y + 20), (x + 160, y + 48)):
        d.ellipse([sx0 - 1, sy0 - 1, sx0 + 1, sy0 + 1], fill=WHITE)
    d.ellipse([x + 0, y + 6, x + 38, y + 56], fill=(62, 124, 166))
    d.polygon([(x + 16, y + 20), (x + 26, y + 16), (x + 32, y + 26),
               (x + 20, y + 32)], fill=(78, 138, 90))
    d.arc([x + 0, y + 6, x + 38, y + 56], 300, 60, fill=WHITE, width=3)
    # trajectory arcs (hill over the spacecraft, inside the box)
    d.arc([x + 30, y + 2, x + 170, y + 66], 200, 260, fill=WHITE, width=3)
    d.arc([x + 30, y + 2, x + 170, y + 66], 280, 340, fill=WHITE, width=3)
    # spacecraft: central bus + solid gold panels + dish
    d.rectangle([x + 92, y + 17, x + 112, y + 23], fill=(217, 164, 65))
    d.rectangle([x + 112, y + 14, x + 128, y + 26], fill=(217, 164, 65))
    d.rectangle([x + 128, y + 17, x + 148, y + 23], fill=(217, 164, 65))
    d.polygon([(x + 116, y + 14), (x + 120, y + 6), (x + 124, y + 14)],
              fill=(217, 164, 65))


def scene_papua(d, x, y):
    # Refined per spec s9.6: hills behind the houses, varied house
    # heights, bigger flames on house 2, embers.
    d.rectangle([x, y, x + 187, y + 56], fill=(201, 106, 59))
    d.polygon([(x, y + 56), (x + 60, y + 30), (x + 130, y + 40),
               (x + 187, y + 28), (x + 187, y + 56)], fill=(90, 50, 32))
    d.rectangle([x + 8, y + 36, x + 52, y + 56], fill=(43, 43, 43))
    d.polygon([(x + 4, y + 36), (x + 30, y + 22), (x + 56, y + 36)],
              fill=(43, 43, 43))
    d.rectangle([x + 70, y + 30, x + 120, y + 56], fill=(43, 43, 43))
    d.polygon([(x + 66, y + 30), (x + 95, y + 16), (x + 124, y + 30)],
              fill=(43, 43, 43))
    d.rectangle([x + 132, y + 38, x + 180, y + 56], fill=(43, 43, 43))
    d.polygon([(x + 128, y + 38), (x + 156, y + 26), (x + 184, y + 38)],
              fill=(43, 43, 43))
    d.rectangle([x + 18, y + 42, x + 28, y + 50], fill=WHITE)
    d.polygon([(x + 88, y + 30), (x + 95, y + 10), (x + 102, y + 30)],
              fill=FIRE)
    d.polygon([(x + 92, y + 30), (x + 97, y + 18), (x + 101, y + 30)],
              fill=RED)
    d.ellipse([x + 88, y + 6, x + 92, y + 10], fill=FIRE)
    d.ellipse([x + 100, y + 10, x + 104, y + 14], fill=FIRE)
    d.ellipse([x + 90, y + 2, x + 112, y + 14], fill=(138, 143, 152))


def scene_california(d, x, y):
    # Refined per spec s9.7: car enlarged to 100 px, 3 px rain and
    # waves, flood water half-submerging the car. The rain gauge is
    # dropped (collided with the pill and the numeral bug).
    d.rectangle([x, y, x + 187, y + 56], fill=SLATE)
    for i in range(6):
        d.line([x + 14 + i * 28, y + 4, x + 8 + i * 28, y + 18],
               fill=WHITE, width=3)
    d.rectangle([x + 30, y + 34, x + 130, y + 46], fill=(43, 43, 43))
    d.rectangle([x + 48, y + 24, x + 112, y + 34], fill=(43, 43, 43))
    d.rectangle([x + 54, y + 27, x + 68, y + 33], fill=(120, 140, 160))
    d.rectangle([x + 90, y + 27, x + 106, y + 33], fill=(120, 140, 160))
    d.rectangle([x, y + 38, x + 187, y + 56], fill=(62, 124, 166))
    for wy in (y + 44, y + 50):
        d.line([x + 6, wy, x + 60, wy - 2, x + 120, wy, x + 181, wy - 2],
               fill=WHITE, width=3)


def scene_nvidia(d, x, y):
    # Redrawn per spec s9.8: light hearing room (PAPER ground) with a
    # big chip, circuit traces, red/blue banners, desk, microphone and
    # nameplate. No witness figure (chip + hearing furniture is the
    # story's readable object at 187x56).
    d.rectangle([x, y, x + 187, y + 56], fill=PAPER)
    d.rectangle([x + 34, y + 6, x + 46, y + 46], fill=RED)
    d.rectangle([x + 140, y + 6, x + 152, y + 46], fill=BLUE)
    d.line([x + 46, y + 26, x + 58, y + 26], fill=TRAIN_GREEN, width=3)
    d.line([x + 129, y + 26, x + 140, y + 26], fill=TRAIN_GREEN, width=3)
    d.rectangle([x + 58, y + 6, x + 129, y + 46], fill=TRAIN_GREEN)
    d.rectangle([x + 70, y + 16, x + 117, y + 36], fill=GREEN)
    for px0 in (x + 80, x + 90, x + 100, x + 110):
        d.line([px0, y + 5, px0, y + 8], fill=(200, 200, 200), width=3)
        d.line([px0, y + 44, px0, y + 47], fill=(200, 200, 200), width=3)
    for py0 in (y + 16, y + 26, y + 36):
        d.line([x + 67, py0, x + 70, py0], fill=(200, 200, 200), width=3)
        d.line([x + 117, py0, x + 120, py0], fill=(200, 200, 200), width=3)
    d.rectangle([x + 10, y + 46, x + 177, y + 56], fill=(122, 74, 43))
    d.line([x + 160, y + 46, x + 160, y + 36], fill=(20, 20, 20), width=3)
    d.ellipse([x + 157, y + 30, x + 163, y + 36], fill=(20, 20, 20))
    d.rectangle([x + 30, y + 48, x + 70, y + 54], fill=CREAM)


def scene_ebola(d, x, y):
    # Redrawn per spec s9.9: clinic scene — wall + table bands, big red
    # cross, chunky syringe injecting an arm, vial. No toll is printed
    # on this card (corrected 6,082 toll lives in SOURCES.md only).
    d.rectangle([x, y, x + 187, y + 32], fill=(220, 232, 240))
    d.rectangle([x, y + 32, x + 187, y + 56], fill=PAPER)
    d.rectangle([x + 14, y + 6, x + 22, y + 28], fill=RED)
    d.rectangle([x + 8, y + 12, x + 28, y + 20], fill=RED)
    d.polygon([(x + 76, y + 9), (x + 120, y + 37), (x + 112, y + 51),
               (x + 68, y + 23)], fill=WHITE, outline=BLUE, width=2)
    d.line([x + 116, y + 44, x + 130, y + 54], fill=(43, 43, 43), width=3)
    d.line([x + 72, y + 16, x + 60, y + 8], fill=(43, 43, 43), width=4)
    d.line([x + 54, y + 4, x + 66, y + 12], fill=(43, 43, 43), width=3)
    d.rounded_rectangle([x + 120, y + 44, x + 180, y + 56], radius=4,
                        fill=(201, 168, 106))
    d.rectangle([x + 138, y + 20, x + 160, y + 42], fill=(62, 124, 166))
    d.rectangle([x + 142, y + 14, x + 156, y + 20], fill=(43, 43, 43))
    d.rectangle([x + 141, y + 28, x + 157, y + 36], fill=WHITE)


def scene_space(d, x, y):
    # Enlarged per spec s9.10: bigger Earth dome, bigger satellite with
    # wider panels, 3 px dashed threat line, 7 stars.
    d.rectangle([x, y, x + 187, y + 56], fill=(14, 22, 38))
    for sx0, sy0 in ((x + 20, y + 10), (x + 50, y + 8), (x + 170, y + 20),
                     (x + 30, y + 44), (x + 160, y + 44), (x + 90, y + 48),
                     (x + 140, y + 40)):
        d.ellipse([sx0 - 1, sy0 - 1, sx0 + 1, sy0 + 1], fill=WHITE)
    # Earth arc as a dome that fits the 56 px art (a full circle would
    # spill onto the headline; Pillow does not clip).
    d.chord([x + 20, y + 24, x + 167, y + 84], 180, 360,
            fill=(62, 124, 166))
    d.rectangle([x + 76, y + 10, x + 110, y + 30], fill=(138, 143, 152))
    d.rectangle([x + 54, y + 16, x + 76, y + 26], fill=(110, 115, 124))
    d.rectangle([x + 110, y + 16, x + 132, y + 26], fill=(110, 115, 124))
    d.polygon([(x + 93, y + 10), (x + 88, y + 0), (x + 98, y + 0)],
              fill=(138, 143, 152))
    for sx0 in range(132, 152, 7):  # dashed red threat line, 3 px
        d.line([x + sx0, y + 12, x + sx0 + 4, y + 8], fill=RED, width=3)
    d.rectangle([x + 152, y + 6, x + 162, y + 14], fill=(110, 115, 124))
    d.rectangle([x + 146, y + 8, x + 152, y + 12], fill=(110, 115, 124))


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
# Pin 13 offset is (+20,-16) per spec s10.1 (r9 pins need >= 20 px
# centre distance from pin 2).
PINS = [
    (1, 243, 777, 0, 0), (2, 328, 787, 0, 0), (4, 258, 801, 0, 0),
    (5, 246, 795, -14, 10), (6, 196, 807, 0, 0), (7, 339, 789, 12, 12),
    (9, 352, 826, 0, 0), (10, 94, 792, 0, 0), (11, 135, 788, 0, 0),
    (12, 242, 822, -12, 12), (13, 328, 787, 20, -16),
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
    # top-right (global story) — no lat/lon pins for these. Star scaled
    # ~1.3x (span ~18 px); thermometer stem 5 px, bulb r6.
    sx0, sy0 = 46, 750
    d.polygon([(sx0, sy0 - 9), (sx0 + 3, sy0 - 3), (sx0 + 9, sy0 - 3),
               (sx0 + 4, sy0 + 2), (sx0 + 5, sy0 + 9), (sx0, sy0 + 5),
               (sx0 - 5, sy0 + 9), (sx0 - 4, sy0 + 2), (sx0 - 9, sy0 - 3),
               (sx0 - 3, sy0 - 3)], fill=GOLD)
    d.text((58, 744), "8", font=fnt(SANS_B, 11), fill=RED)
    d.rectangle([374, 746, 379, 758], fill=RED)
    d.ellipse([370, 756, 382, 768], fill=RED)
    d.text((360, 744), "3", font=fnt(SANS_B, 11), fill=RED)
    pin_f = fnt(SANS_B, 11)
    for num, tx, ty, dx, dy in PINS:
        px, py = tx + dx, ty + dy
        if dx or dy:
            d.line([tx, ty, px, py], fill=WHITE, width=1)
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED,
                  outline=WHITE, width=1)
        t = str(num)
        d.text((px - d.textlength(t, font=pin_f) / 2, py - 6), t,
               font=pin_f, fill=WHITE)


# ------------------------------------------------------------------ draw ---
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# ---- masthead (date-first, spec s3; D11, D25) ----
d.rectangle([0, 0, W, 96], fill=NAVY)
d.rectangle([0, 92, W, 96], fill=GOLD)  # drawn BEFORE the date text (D25)
_kick = "THE WORLD IN ONE DAY"
_kw = d.textlength(_kick, font=fnt(SANS_B, 14))
assert _kw <= 976, f"masthead kicker too wide: {_kw:.0f}px"
d.text((24, 8), _kick, font=fnt(SANS_B, 14), fill=GOLD_TXT)
_date = "Thursday 3 December 2026"
_dw = d.textlength(_date, font=fnt(SERIF_B, 60))
assert _dw <= 976, f"masthead date too wide: {_dw:.0f}px"
d.text((24, 28), _date, font=fnt(SERIF_B, 60), fill=WHITE)
_lab = "DRAWN SCENES, NOT PHOTOS"
_lw = d.textlength(_lab, font=fnt(SANS_B, 12))
assert 1000 - _lw > 24 + _kw, "masthead label collides with kicker"
d.text((1000 - _lw, 10), _lab, font=fnt(SANS_B, 12), fill=WHITE)

# ---- subhead (D27: y99, not y100 — 18 pt descender clears the strip) ----
_sub_w = d.textlength(SUBTITLE, font=fnt(SANS_B, 18))
assert _sub_w <= 976, f"subhead too wide: {_sub_w:.0f}px"
d.text((24, 99), SUBTITLE, font=fnt(SANS_B, 18), fill=INK)

# ---- numbers strip (6 figures, 32 pt, no date tags — D14) ----
d.rectangle([24, 120, 1000, 176], fill=NAVY)
d.text((32, 123), "THURSDAY IN NUMBERS", font=fnt(SANS_B, 14),
       fill=GOLD_TXT)
for _i, (_fig, _lab2) in enumerate(NUMBERS):
    _cx = 24 + _i * 162
    _fw = d.textlength(_fig, font=fnt(SANS_B, 32))
    assert _fw <= 154, f"number {_fig!r} too wide: {_fw:.0f}px"
    d.text((_cx + 4, 133), _fig, font=fnt(SANS_B, 32), fill=WHITE)
    _lw2 = d.textlength(_lab2, font=fnt(SANS_B, 11))
    # D30: label bound is the 162 px column (label starts cx+4), not
    # the spec's 154 px — "BRENT CRUDE PER BARREL" measures 154.6 px.
    assert _lw2 <= 158, f"number label {_lab2!r} too wide: {_lw2:.0f}px"
    d.text((_cx + 4, 163), _lab2, font=fnt(SANS_B, 11), fill=GOLD_TXT)
    _bb = d.textbbox((_cx + 4, 163), _lab2, font=fnt(SANS_B, 11))
    assert _bb[3] <= 175, f"number label ink bottom {_bb[3]} > 175"

# ---- UTC timeline strip (6 events, 12 pt — D23) ----
d.rectangle([24, 176, 1000, 200], fill=WHITE)
d.line([24, 176, 1000, 176], fill=HAIRLINE, width=1)
d.line([24, 199, 1000, 199], fill=HAIRLINE, width=1)
_tx, _ty = 24, 181
_sep = " \u2192 "
for _i, (_time, _label) in enumerate(TIMELINE):
    if _i:
        _sw = d.textlength(_sep, font=fnt(SANS_B, 12))
        d.text((_tx, _ty), _sep, font=fnt(SANS_B, 12), fill=NAVY)
        _tx += _sw
    _tw2 = d.textlength(_time, font=fnt(SANS_B, 12))
    d.text((_tx, _ty), _time, font=fnt(SANS_B, 12), fill=RED)
    _tx += _tw2 + 4
    _lw3 = d.textlength(_label, font=fnt(SANS, 12))
    d.text((_tx, _ty), _label, font=fnt(SANS, 12), fill=INK)
    _tx += _lw3
assert _tx <= 1000, f"timeline too wide: ends x{_tx}"
print(f"timeline ends x{_tx} (limit 1000)")

# ---- hero row (kickers, title-case 30 pt headlines, WHY IT MATTERS) ----
for _i, (_num, _acc, _pill, _pfill, _badge, _scene, _kick, _head, _deck,
         _dsrc, _why, _reg) in enumerate(HEROES):
    hx, hy = 24 + _i * 329, 202
    SCENES[_scene](d, hx, hy)
    d.rectangle([hx, hy, hx + 317, hy + 140], outline=_acc, width=2)
    if _badge:
        _bw = badge(d, hx + 8, hy + 8, _badge, fnt(SANS_B, 13))
        assert _bw <= 300, f"hero {_num} badge too wide"
    _pw = pill(d, hx + 317 - 6, hy + 6, _pill, fnt(SANS_B, 11), _pfill, 6)
    assert _pw <= 300, f"hero {_num} pill too wide"
    # uniform red number bug (D18), r19
    num_bug(d, hx + 17, hy + 171, 19, _num, RED, fnt(SANS_B, 24))
    _kw2 = d.textlength(_kick, font=fnt(SANS_B, 12))
    assert _kw2 <= 273, f"hero {_num} kicker too wide: {_kw2:.0f}px"
    d.text((hx + 44, hy + 146), _kick, font=fnt(SANS_B, 12), fill=RED)
    _hl = wrap(d, _head, fnt(LIB_SERIF_B, 30), 273)
    assert len(_hl) <= 2, f"hero {_num} headline {len(_hl)} lines"
    _yy = hy + 160
    for _line in _hl:
        _w = d.textlength(_line, font=fnt(LIB_SERIF_B, 30))
        assert _w <= 273, f"hero {_num} headline too wide: {_line!r}"
        d.text((hx + 44, _yy), _line, font=fnt(LIB_SERIF_B, 30), fill=INK)
        _yy += 30
    _dw = d.textlength(_deck, font=fnt(SANS, 15))
    _sw2 = d.textlength(" \u2014 " + _dsrc, font=fnt(SANS_B, 15))
    assert _dw + _sw2 <= 317, f"hero {_num} deck too wide: {_dw + _sw2:.0f}px"
    d.text((hx, hy + 214), _deck, font=fnt(SANS, 15), fill=GREY)
    d.text((hx + _dw, hy + 214), " \u2014 " + _dsrc, font=fnt(SANS_B, 15),
           fill=_acc)
    _why_lab = "WHY IT MATTERS \u2014 "
    _wl = d.textlength(_why_lab, font=fnt(SANS_B, 13))
    _wt = d.textlength(_why, font=fnt(SANS, 13))
    assert _wl + _wt <= 317, f"hero {_num} WHY too wide: {_wl + _wt:.0f}px"
    d.text((hx, hy + 228), _why_lab, font=fnt(SANS_B, 13), fill=RED)
    d.text((hx + _wl, hy + 228), _why, font=fnt(SANS, 13), fill=INK)
    # D24: hero 3 WHY ink bottom is hy+243, 4 px past the spec's hy+239
    # assert; the only hard limit is the small-card row at hy+248.
    _wb1 = d.textbbox((hx, hy + 228), _why_lab, font=fnt(SANS_B, 13))
    _wb2 = d.textbbox((hx + _wl, hy + 228), _why, font=fnt(SANS, 13))
    assert max(_wb1[3], _wb2[3]) <= hy + 248, \
        f"hero {_num} WHY ink bottom {max(_wb1[3], _wb2[3])}"
    print(f"hero {_num}: headline {len(_hl)} lines, deck {_dw + _sw2:.0f}px, "
          f"WHY {_wl + _wt:.0f}px")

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
    # uniform red number bug (D18), r12
    num_bug(d, cx + 16, cy + 20, 12, _num, RED, fnt(SANS_B, 13))
    _pw = pill(d, cx + 187 - 4, cy + 8, _pill, fnt(SANS_B, 10), _pfill, 5)
    assert _pw <= 179, f"card {_num} pill too wide"
    if _badge:
        _bw = badge(d, cx + 187 - 8 - (d.textlength(_badge,
                    font=fnt(SANS_B, 12)) + 12), cy + 32, _badge,
                    fnt(SANS_B, 12))
        assert _bw <= 70, f"card {_num} badge too wide"
    _hl = wrap(d, _head, fnt(LIB_SERIF_B, 19), 179)
    assert len(_hl) <= 2, f"card {_num} headline {len(_hl)} lines"
    _yy = cy + 60
    for _line in _hl:
        _w = d.textlength(_line, font=fnt(LIB_SERIF_B, 19))
        assert _w <= 179, f"card {_num} headline too wide: {_line!r}"
        d.text((cx + 4, _yy), _line, font=fnt(LIB_SERIF_B, 19), fill=INK)
        _yy += 21
    _dw = d.textlength(_deck, font=fnt(SANS, 13))
    assert _dw <= 179, f"card {_num} deck too wide: {_dw:.0f}px"
    d.text((cx + 4, cy + 100), _deck, font=fnt(SANS, 13), fill=GREY)
    _sw3 = d.textlength(_src, font=fnt(SANS_B, 11))
    assert _sw3 <= 179, f"card {_num} source too wide: {_sw3:.0f}px"
    d.text((cx + 4, cy + 112), _src, font=fnt(SANS_B, 11), fill=_acc)
    _sb = d.textbbox((cx + 4, cy + 112), _src, font=fnt(SANS_B, 11))
    assert _sb[3] <= cy + 123, f"card {_num} source ink bottom {_sb[3]}"
    print(f"card {_num}: headline {len(_hl)} lines, deck {_dw:.0f}px")

# ---- map + tail ----
d.rectangle([24, 714, 400, 938], fill=WHITE, outline=CARD_OUTLINE, width=1)
_mtw = d.textlength(MAP_TITLE, font=fnt(SANS_B, 13))
assert _mtw <= 360, f"map title too wide: {_mtw:.0f}px"
d.text((32, 720), MAP_TITLE, font=fnt(SANS_B, 13), fill=NAVY)
draw_map(d)
for _ly, _lt in ((912, MAP_LEGEND1), (924, MAP_LEGEND2)):
    _lw4 = d.textlength(_lt, font=fnt(SANS, 11))
    assert _lw4 <= 360, f"map legend too wide: {_lt!r} {_lw4:.0f}px"
    d.text((32, _ly), _lt, font=fnt(SANS, 11), fill=MUTED)

d.rectangle([412, 714, 1000, 938], fill=WHITE, outline=CARD_OUTLINE,
            width=1)
_ttw = d.textlength(TAIL_TITLE, font=fnt(SANS_B, 13))
assert _ttw <= 570, f"tail title too wide: {_ttw:.0f}px"
d.text((420, 720), TAIL_TITLE, font=fnt(SANS_B, 13), fill=NAVY)
for _idx, (_n, _tag, _txt, _reg) in enumerate(TAIL):
    _tx0 = 420 + (_idx // 9) * 288
    _ty0 = 748 + (_idx % 9) * 20
    _num_s = f"{_n}. "
    _tag_s = f"{_tag} \u2014 "
    _nw = d.textlength(_num_s, font=fnt(SANS_B, 13))
    _gw = d.textlength(_tag_s, font=fnt(SANS_B, 13))
    _tw5 = d.textlength(_txt, font=fnt(SANS, 13))
    assert _nw + _gw + _tw5 <= 288, \
        f"tail {_n} too wide: {_nw + _gw + _tw5:.0f}px"
    d.text((_tx0, _ty0), _num_s, font=fnt(SANS_B, 13),
           fill=REGION_COLOUR[_reg])
    d.text((_tx0 + _nw, _ty0), _tag_s, font=fnt(SANS_B, 13), fill=INK)
    d.text((_tx0 + _nw + _gw, _ty0), _txt, font=fnt(SANS, 13), fill=GREY)

# ---- NOT-3-DECEMBER box (3 lines, 54 px — D20; lines 1 px up, D26) ----
d.rectangle([24, 944, 1000, 998], fill=WHITE, outline=RED, width=2)
_n1w = (d.textlength(NOT1_LABEL, font=fnt(SANS_B, 13))
        + d.textlength(NOT1_REST, font=fnt(SANS, 13)))
assert _n1w <= 960, f"NOT box line 1 too wide: {_n1w:.0f}px"
d.text((32, 949), NOT1_LABEL, font=fnt(SANS_B, 13), fill=RED)
d.text((32 + d.textlength(NOT1_LABEL, font=fnt(SANS_B, 13)), 949),
       NOT1_REST, font=fnt(SANS, 13), fill=INK)
_n2w = d.textlength(NOT2, font=fnt(SANS, 13))
assert _n2w <= 960, f"NOT box line 2 too wide: {_n2w:.0f}px"
d.text((32, 966), NOT2, font=fnt(SANS, 13), fill=INK)
_n3w = d.textlength(NOT3, font=fnt(SANS, 13))
assert _n3w <= 960, f"NOT box line 3 too wide: {_n3w:.0f}px"
d.text((32, 983), NOT3, font=fnt(SANS, 13), fill=DATE_GREY)

# ---- credit ----
_cw = d.textlength(CREDIT, font=fnt(SANS, 11))
assert _cw <= 976, f"credit too wide: {_cw:.0f}px"
d.text((24, 1004), CREDIT, font=fnt(SANS, 11), fill=DATE_GREY)

img.save("entry.png", optimize=True)
print(f"saved entry.png {img.size}, stories={TOTAL_STORIES}, "
      f"regions={len(REGIONS)}")
