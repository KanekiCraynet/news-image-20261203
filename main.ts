// Entry point for the news-image v8 bundle (Node 22+).
//
// draw_entry.py has already rendered the front page into
// output/entry.png next to this file: "The World in One Day —
// Thursday 3 December 2026", 1024x1024, 31 stories (13 featured
// heroes and cards with drawn scenes, 18 briefs in two columns),
// dark-navy numbers band, pinned world map, 15-item DATE CHECK
// box. All this module does is carry that finished PNG into
// /output/entry.png, the path the bundler reads, creating
// /output first when it is missing.
//
// No rendering happens here and nothing is fetched: the image
// is produced locally by the Python renderer, so this step is
// a plain file copy with a clear failure if the render is absent.

import { copyFile, mkdir, stat } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const OUTPUT_DIR = "/output";
const ENTRY_NAME = "entry.png";

async function main(): Promise<void> {
  const here = dirname(fileURLToPath(import.meta.url));
  const from = join(here, "output", ENTRY_NAME);
  const to = join(OUTPUT_DIR, ENTRY_NAME);
  const info = await stat(from);
  if (info.size === 0) {
    throw new Error(`rendered entry is empty: ${from}`);
  }
  await mkdir(OUTPUT_DIR, { recursive: true });
  await copyFile(from, to);
  console.log(`copied ${from} -> ${to} (${info.size} bytes)`);
}

main().catch((error) => {
  console.error("failed to copy entry.png:", error);
  process.exit(1);
});
