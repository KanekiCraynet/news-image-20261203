# The World in One Day — 3 December 2026

[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/KanekiCraynet/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/KanekiCraynet/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

One image summing up world news of Thursday 3 December 2026, for the
make.fun bounty [`news-image-20261203`](https://make.fun/bounty/news-image-20261203).

Six lead stories fill the front page: Russian strikes kill 25 across
Ukraine, damaging the German embassy in Kyiv; the US Senate unanimously
passes the Epstein Files Transparency Act II, a day after the House
voted 419–4; Kim Jong Un meets Xi Jinping in Beijing on his first state
visit; Nvidia chief Jensen Huang faces a Senate hearing over advanced AI
chips reaching China; at least 17 are killed in unrest in Papua,
Indonesia; and debris from an intercepted Houthi missile hits an office
tower in Riyadh, injuring four. Twelve more stories run in the World in
Brief band — including Warren Buffett's death, dated 1 December — and
four footer items close the page.

## How it is built

- `draw_entry.py` — the build script that drew `entry.png` with Pillow
  (DejaVu fonts). Run `python3 draw_entry.py` to regenerate it. The
  build is deterministic: fixed text, fonts, colours and layout, no
  timestamps, no network, no randomness.
- `main.ts` — Node 22 entrypoint (standard library only): copies
  `entry.png` to `/output/entry.png` and prints any gate-limit breach
  (PNG magic, 1024×1024, at most 1 MiB).
- `SOURCES.md` — the verified news facts in the image and their sources.
- `LICENSE` — MIT.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```
