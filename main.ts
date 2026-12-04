// Entry point for the news-image v5 bundle (Node 22).
//
// draw_entry.py already rendered the front page. This file only
// carries the finished entry.png sitting next to it into
// /output/entry.png, making /output first when it is absent.

import { copyFile, mkdir } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const OUTPUT_DIR = "/output";
const OUTPUT_FILE = "entry.png";

async function placeEntry(): Promise<string> {
  const here = dirname(fileURLToPath(import.meta.url));
  const source = join(here, OUTPUT_FILE);
  const target = join(OUTPUT_DIR, OUTPUT_FILE);
  await mkdir(OUTPUT_DIR, { recursive: true });
  await copyFile(source, target);
  return `copied ${source} -> ${target}`;
}

placeEntry()
  .then((message) => {
    console.log(message);
  })
  .catch((error) => {
    console.error("failed to copy entry.png:", error);
    process.exit(1);
  });
