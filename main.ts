// Entry point for the news-image v4 bundle (Node 22).
//
// The front page is already rendered by draw_entry.py. This file
// only moves the finished entry.png sitting next to it into
// /output/entry.png, creating /output first when it is missing.

import { copyFile, mkdir } from "node:fs/promises";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const OUTPUT_DIR = "/output";
const OUTPUT_FILE = "entry.png";

async function copyEntry(): Promise<void> {
  const here = fileURLToPath(new URL(".", import.meta.url));
  const from = join(here, "entry.png");
  const to = join(OUTPUT_DIR, OUTPUT_FILE);
  await mkdir(OUTPUT_DIR, { recursive: true });
  await copyFile(from, to);
  const done = `copied ${from} -> ${to}`;
  console.log(done);
}

try {
  await copyEntry();
} catch (error) {
  const reason = "failed to copy entry.png:";
  console.error(reason, error);
  process.exit(1);
}
