# The World in One Day — 3 December 2026

[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/KanekiCraynet/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/KanekiCraynet/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

One image summing up world news of Thursday 3 December 2026, for the
make.fun bounty [`news-image-20261203`](https://make.fun/bounty/news-image-20261203).

**31 stories across 10 regions**, drawn as a newspaper front page.
The masthead is date-first: **"Thursday 3 December 2026"** in 60 pt serif
is the biggest type on the page, above the kicker "THE WORLD IN ONE DAY".

## What is on the page

- **Three hero scenes.** A dark Kyiv night cityscape — Russian strikes
  kill 25 across Ukraine, six at a Kharkiv bus station; Kim Jong Un's
  green train heading home from China, past mountains and a
  "TO PYONGYANG" station sign (first state visit by a North Korean
  leader to China in 44 years); and the November climate chart —
  the first month ever above 2 °C (+2.05 °C, 15 days at or above 2 °C).
  Each hero has a red-caps kicker and a "WHY IT MATTERS" line.
- **Ten small scenes** below the heroes: Riyadh tower debris (4 hurt),
  Gaza tents flooded (20,000+), the Mauritania boat (224 feared dead),
  Kim Keon Hee's term upheld (5 years), Europa Clipper's Earth flyby,
  Papua unrest (17 killed), record rain in California, the Nvidia
  hearing, the Congo Ebola vaccine trial, and China's tested space weapon.
- **A six-figure strip** — 25 killed in Ukraine, 224 feared dead at sea,
  +2.05 °C in November, 20,000+ Gaza tents flooded, 17 killed in Papua,
  Brent crude $95.53 — with no date tags on the figures.
- **A six-slot UTC timeline**, from the Kyiv strikes (Wed 2 Dec) through
  the Riyadh hit (01:59 AST), the claimed 918 drones overnight, the
  Nvidia hearing (10:00 EST), Kim heading home, and the Clipper flyby
  (20:14 UTC).
- **A pinned world map** (13 featured stories) beside a numbered tail of
  **18 more** stories (14–31), from NATO and the Pope to the MLB lockout,
  the yen past 160, and the UN's Lebanon war-crimes report (Dec 1).
- **A three-line NOT-3-DECEMBER box**, for the big stories that did not
  happen on 3 December: Warren Buffett died Tue 1 Dec; the Epstein bill
  passed the Senate Wed 2 Dec (House 419–4 Tue 1 Dec); Kyiv was struck
  Wed 2 Dec — today, Kyiv counts the dead — and Kim arrived in Beijing
  Mon 1 Dec, the visit ending today. Buffett and the Epstein bill appear
  nowhere else on the page.

## Date discipline

Stories that happened on 1–2 December in local time but reached world
audiences on 3 December carry their local dates on the image (Kyiv
strikes Wed 2 Dec, Mauritania boat Dec 1, November climate Dec 2) and
are never presented as 3 December events. The Nvidia hearing is shown
as a preview — "HUANG FACES SENATE", PREVIEW pill — because testimony
could not be confirmed at build time; no outcome is claimed. Every
featured card carries a CONFIRMED, REPORTED or PREVIEW pill; see
`SOURCES.md` for the verified facts behind each story.

## How it is built

- `draw_entry.py` — the build script that drew `entry.png` with Pillow
  (Liberation type; DejaVu Serif Bold for the masthead date only).
  Run `python3 draw_entry.py` to regenerate it. The build is
  deterministic: fixed text, fonts, colours and layout, no timestamps,
  no network, no randomness. `entry.png` is 1024×1024, 220,182 bytes
  (sha256 `3c076a95a12313e19ea52193093eb8503e11e5d4fbb4c0f07d1b4e3a482ac509`).
  All scenes are drawn with Pillow — drawn scenes, not photos.
- `main.ts` — Node 22 entrypoint (standard library only): copies
  `entry.png` to `/output/entry.png` and prints any gate-limit breach
  (PNG magic, 1024×1024, at most 1 MiB).
- `SOURCES.md` — the verified news facts in the image and their sources.
- `LICENSE` — MIT.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```
