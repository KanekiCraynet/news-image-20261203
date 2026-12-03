// News-image entry (Node 22, standard library only): copies the entry.png
// beside this file to /output/entry.png. Outside the grader's container,
// MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// The image (drawn by draw_entry.py, Pillow + Liberation fonts, DejaVu
// Serif Bold for the masthead date) sums up world
// news of Thursday 3 December 2026 as an illustration-led front page:
// 31 stories across 10 regions — 3 large hero scenes (Ukraine strikes,
// Kim heading home from China, November first month above 2 °C), 10 small
// scenes, a numbers strip, a UTC timeline, a pinned world map, a numbered
// tail of 18 more stories, and a NOT-3-DECEMBER box (Buffett died 1 Dec;
// Epstein bill passed 2 Dec). Drawn scenes, not photos (see SOURCES.md).
// Gate limits: PNG or JPEG, at most 1 MiB and 1024x1024 px. This file is
// 1024x1024 PNG, well under 1 MiB. The check below prints any limit it
// breaks.

import { copyFileSync } from 'node:fs';
import { closeSync, fstatSync, openSync, readSync } from 'node:fs';
import { join } from 'node:path';

const src = new URL('./entry.png', import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
copyFileSync(src, join(outDir, 'entry.png'));

const fd = openSync(src, 'r');
try {
  const bytes = fstatSync(fd).size;
  const head = Buffer.alloc(Math.min(bytes, 24));
  readSync(fd, head, 0, head.length, 0);
  const isPng =
    head.length >= 24 &&
    head[0] === 0x89 && head[1] === 0x50 && head[2] === 0x4e && head[3] === 0x47 &&
    String.fromCharCode(...head.subarray(12, 16)) === 'IHDR';
  const width = isPng ? head.readUInt32BE(16) : 0;
  const height = isPng ? head.readUInt32BE(20) : 0;
  if (!isPng) console.error('main.ts: entry.png is not a PNG');
  if (bytes > 1048576) console.error(`main.ts: entry.png is ${bytes} bytes (max 1048576)`);
  if (width > 1024 || height > 1024) console.error(`main.ts: entry.png is ${width}x${height} (max 1024x1024)`);
} finally {
  closeSync(fd);
}
