#!/usr/bin/env python3
"""Draw entry.png: a one-page newspaper front page summing up world news
of Thursday 3 December 2026. Every fact comes from research/facts.json
(verified against SOURCES.md: One Turn 3 Dec 2026 day page, corroborated
by BBC, CNN, Reuters, The Guardian). No fact was invented.
Run: python3 draw_entry.py  -> writes entry.png (1024x1024, < 1 MiB).
Deterministic: fixed text, fonts, colours and layout, no timestamps,
no network, no randomness.

Layout (v4 of the 29 Nov v3 grid): lead panel 1 with a 26 pt headline
and a gold rule; source credits 13 pt bold in the panel colour; brief
band tightened to 17 px pitch; DATE CHECK label in bold red.
Date discipline: Buffett died Tue 1 Dec (brief only, labelled Dec 1);
the Nvidia hearing was scheduled Thu 3 Dec 10:00 Washington time and
had not happened at verification time, so the panel says "faces" and
reports only pre-released testimony, no outcome; Ukraine strikes were
Wed 2 Dec Kyiv time, toll reported through 3 Dec, so the image says
"strikes kill 25" with no local date claim.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (20, 20, 20)
NAVY = (18, 33, 61)
RED = (178, 34, 34)
BLUE = (27, 77, 146)
GREEN = (46, 125, 87)
PURPLE = (106, 76, 147)
GOLD = (176, 141, 42)
GREY = (35, 35, 35)
MUTED = (120, 115, 105)
DATE_GREY = (90, 85, 75)
HAIRLINE = (200, 195, 185)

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


# (tag, colour, headline lines, body, source credit) — every fact from
# research/facts.json, wording verbatim (QA fix round: F-1–F-3 restored).
PANELS = [
    ("UKRAINE", RED,
     ["RUSSIAN STRIKES KILL", "25 ACROSS UKRAINE"],
     "Drones and missiles hit Kyiv and Kharkiv; a bus station strike "
     "killed six. A drone damaged the German embassy and the opera house.",
     "BBC \u00b7 ONE TURN", True),
    ("EPSTEIN", BLUE,
     ["SENATE PASSES EPSTEIN", "FILES BILL"],
     "Senators unanimously pass Epstein Files Transparency Act II, "
     "a day after the House voted 419-4. It now goes to President "
     "Trump to sign.",
     "CNN \u00b7 ONE TURN", False),
    ("KIM-XI", PURPLE,
     ["KIM AND XI PLEDGE", "CLOSER TIES"],
     "Kim Jong Un met Xi Jinping in Beijing on his first state "
     "visit, then toured Tianjin before heading home by train.",
     "REUTERS \u00b7 ONE TURN", False),
    ("NVIDIA", GREEN,
     ["HUANG FACES SENATE", "OVER CHINA CHIPS"],
     "Nvidia CEO Jensen Huang faces a public Senate hearing over "
     "advanced AI chips reaching China. He vows to probe the Megaspeed "
     "diversion claims.",
     "BBC \u00b7 ONE TURN", False),
    ("PAPUA", RED,
     ["AT LEAST 17 KILLED IN", "PAPUA UNREST"],
     "Mobs burned homes and shops in Jayapura and Paniai amid "
     "independence anniversary tensions. Six children were among "
     "the dead.",
     "THE GUARDIAN \u00b7 ONE TURN", False),
    ("RIYADH", BLUE,
     ["HOUTHI MISSILE DEBRIS", "HITS RIYADH TOWER"],
     "Debris from an intercepted Houthi cruise missile hit an "
     "office tower in Riyadh, injuring four people, Saudi Civil "
     "Defence said.",
     "REUTERS \u00b7 ONE TURN", False),
]

# (tag, one-line story) — every item verified in SOURCES.md, 3 Dec 2026.
# Order: Buffett first (dated 1 Dec), then conflict/diplomacy, space,
# health, weather, migration, Sudan, Kenya, PNG, courts, India closer.
BRIEFS = [
    ("OBIT", "Buffett dies at 96 (Dec 1)"),
    ("NATO", "Rubio warns Ukraine war may spread"),
    ("POPE", "Settler church attacks 'racist'"),
    ("SPACE", "Pentagon: China tested space weapon"),
    ("EBOLA", "Congo trials vaccine; 6,025 dead"),
    ("STORM", "Record rain floods California; 3 dead"),
    ("BOAT", "100+ feared dead off Mauritania"),
    ("SUDAN", "UAE quits peace Quad; famine warning"),
    ("KENYA", "Commercial oil production begins"),
    ("PNG", "Parliament rejects Bougainville vote"),
    ("COURT", "Supreme Court weighs AR-15 bans"),
    ("INDIA", "Parliament passes seats redraw bill"),
]

SUBTITLE = ("18 stories \u00b7 8 regions \u2014 Ukraine strikes, "
            "Epstein bill, Kim in Beijing")
DATE_CHECK_LABEL = "DATE CHECK \u2014 "
DATE_CHECK_REST = ("Buffett died Tue 1 Dec, not today. Epstein vote "
                   "Wed 2 Dec; Kim visit 1\u20133 Dec; Nvidia hearing "
                   "Thu 3 Dec, preview.")
# Ticker: all four facts.json ticker items verbatim, rebalanced across
# the two lines (single-space separators, 15 pt) so each line fits 928 px.
TICKER_1 = ("ALSO \u00b7 MLB locks out players; 2027 season start in doubt "
            "\u00b7 Fort Hood shooter execution cleared for Saturday")
TICKER_2 = ("Oil stays high as Hormuz tensions and US blockade continue "
            "\u00b7 Yen passes 160 per dollar; US yields above 5%")
CREDIT = "Sources: BBC, CNN, Reuters, The Guardian, One Turn \u2014 3 Dec 2026."

# Refuse to render while any placeholder remains.
for _s in ([SUBTITLE, DATE_CHECK_REST, TICKER_1, TICKER_2, CREDIT]
          + [b for _p in PANELS for b in (_p[2] + [_p[3], _p[4]])]
          + [t for _t, t in BRIEFS]):
    assert "[VERIFY]" not in _s, f"unresolved placeholder: {_s!r}"

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# ---- masthead ----
d.rectangle([0, 0, W, 128], fill=NAVY)
d.text((32, 12), "THE WORLD IN ONE DAY", font=fnt(SERIF_B, 54), fill=(255, 255, 255))
d.text((32, 78), "THURSDAY, 3 DECEMBER 2026", font=fnt(SANS_B, 27), fill=(255, 214, 90))
d.rectangle([0, 128, W, 133], fill=GOLD)
_sub_w = d.textlength(SUBTITLE, font=fnt(SANS_B, 20))
assert _sub_w <= 960, f"subtitle too wide: {_sub_w:.0f}px"
d.text((32, 141), SUBTITLE, font=fnt(SANS_B, 20), fill=INK)

# ---- panels: 2 cols x 3 rows ----
x0, y0 = 32, 172
pw, ph, gapx, gapy = 464, 196, 32, 10
body_f = fnt(SANS, 17)
for i, (tag, colour, head_lines, body, source, is_lead) in enumerate(PANELS):
    x = x0 + (i % 2) * (pw + gapx)
    y = y0 + (i // 2) * (ph + gapy)
    d.rectangle([x, y, x + pw, y + ph], fill=(255, 255, 255),
                outline=(180, 175, 165), width=2)
    d.rectangle([x, y, x + pw, y + 7], fill=colour)
    d.ellipse([x + 14, y + 18, x + 54, y + 58], fill=colour)
    num = fnt(SANS_B, 24)
    t = str(i + 1)
    d.text((x + 34 - d.textlength(t, font=num) / 2, y + 22), t,
           font=num, fill=(255, 255, 255))
    d.text((x + 66, y + 24), tag, font=fnt(SANS_B, 19), fill=colour)
    if is_lead:
        head_f = fnt(SERIF_B, 26)
        yy = y + 46
        pitch = 30
        max_body_lines = 3
        body_y = y + 112
        body_pitch = 20
    else:
        head_f = fnt(SERIF_B, 24)
        yy = y + 50
        pitch = 30
        max_body_lines = 3
        body_y = y + 110
        body_pitch = 21
    assert len(head_lines) <= 2, f"panel {i+1} headline too many lines"
    for line in head_lines:
        w = d.textlength(line, font=head_f)
        assert w <= 380, f"panel {i+1} headline too wide: {line!r} {w:.0f}px"
        d.text((x + 66, yy), line, font=head_f, fill=INK)
        yy += pitch
    if is_lead:
        # Gold underline: the lead panel's visual signature.
        d.rectangle([x + 66, y + 106, x + pw - 16, y + 109], fill=GOLD)
    yy = body_y
    lines = wrap(d, body, body_f, pw - 24)
    assert len(lines) <= max_body_lines, \
        f"panel {i+1} body too long: {len(lines)} lines (max {max_body_lines})"
    for line in lines:
        d.text((x + 16, yy), line, font=body_f, fill=GREY)
        yy += body_pitch
    body_bottom = yy - 21 + 17
    assert body_bottom <= y + ph - 27, \
        f"panel {i+1} body overflows: bottom {body_bottom} vs {y + ph - 27}"
    print(f"panel {i+1} {tag}: {len(lines)} body lines, bottom y+{body_bottom - y}")
    # source credit, bottom-anchored on a hairline rule
    d.line([x + 16, y + ph - 22, x + pw - 16, y + ph - 22], fill=HAIRLINE, width=1)
    d.text((x + 16, y + ph - 17), f"SOURCE: {source}",
           font=fnt(SANS_B, 13), fill=colour)

# ---- world in brief: 12 more stories, 2 cols x 6 rows ----
# O-1 fix: by 780 -> 784 so the heading clears the row-3 panel bottom edge.
by = 784
d.text((32, by), "WORLD IN BRIEF \u2014 12 MORE STORIES, 3 DECEMBER",
       font=fnt(SANS_B, 16), fill=NAVY)
d.line([32, by + 24, W - 32, by + 24], fill=GOLD, width=2)
brief_f = fnt(SANS, 15)
brief_b = fnt(SANS_B, 15)
row_h = 17
for j, (tag, text) in enumerate(BRIEFS):
    bx = 32 + (j % 2) * 496
    yy = by + 30 + (j // 2) * row_h
    bullet = "\u2022 "
    d.text((bx, yy), bullet + tag, font=brief_b, fill=NAVY)
    tx = bx + d.textlength(bullet + tag + " ", font=brief_b)
    w = d.textlength(text, font=brief_f)
    assert tx + w <= bx + 464, f"brief {j+1} too wide: {tag} {text!r}"
    d.text((tx, yy), text, font=brief_f, fill=GREY)
    print(f"brief {j+1} {tag}: {text}")

# ---- date check ----
dy = 916
_dc_label_f = fnt(SANS_B, 14)
_dc_rest_f = fnt(SANS, 14)
_dc_w = (d.textlength(DATE_CHECK_LABEL, font=_dc_label_f)
         + d.textlength(DATE_CHECK_REST, font=_dc_rest_f))
assert _dc_w <= 960, f"date check too wide: {_dc_w:.0f}px"
d.text((32, dy), DATE_CHECK_LABEL, font=_dc_label_f, fill=RED)
d.text((32 + d.textlength(DATE_CHECK_LABEL, font=_dc_label_f), dy),
       DATE_CHECK_REST, font=_dc_rest_f, fill=DATE_GREY)

# ---- footer ticker ----
fy = 936
d.rectangle([32, fy, W - 32, fy + 48], fill=NAVY)
for _txt, _yy, _fill in ((TICKER_1, fy + 4, (255, 255, 255)),
                         (TICKER_2, fy + 25, (255, 214, 90))):
    _w = d.textlength(_txt, font=fnt(SANS_B, 15))
    assert _w <= 928, f"ticker too wide: {_txt!r} {_w:.0f}px"
    d.text((48, _yy), _txt, font=fnt(SANS_B, 15), fill=_fill)
_credit_w = d.textlength(CREDIT, font=fnt(SANS, 12))
assert _credit_w <= 960, f"credit too wide: {_credit_w:.0f}px"
d.text((32, fy + 53), CREDIT, font=fnt(SANS, 12), fill=DATE_GREY)

img.save("entry.png", optimize=True)
print("saved entry.png", img.size)
