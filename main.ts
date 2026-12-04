// Entry point for the news-image v6 bundle (Node 22).
//
// draw_entry.py already rendered the front page. This file only
// moves the finished entry.png sitting next to it into
// /output/entry.png, creating /output first when it is absent.

import { copyFile, mkdir } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const OUTPUT_DIR = "/output";
const ENTRY_NAME = "entry.png";

async function main(): Promise<void> {
  const here = dirname(fileURLToPath(import.meta.url));
  const from = join(here, ENTRY_NAME);
  const to = join(OUTPUT_DIR, ENTRY_NAME);
  await mkdir(OUTPUT_DIR, { recursive: true });
  await copyFile(from, to);
  console.log(`copied ${from} -> ${to}`);
}

main().catch((error) => {
  console.error("failed to copy entry.png:", error);
  process.exit(1);
});
