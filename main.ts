/**
 * News-image v3 bundle entry point (Node 22).
 *
 * Copies the rendered front page (entry.png, sitting next to this file)
 * to /output/entry.png, creating /output when it does not exist yet.
 */

import { copyFile, mkdir } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const targetDir = "/output";
const target = join(targetDir, "entry.png");

async function main(): Promise<void> {
  await mkdir(targetDir, { recursive: true });
  await copyFile(source, target);
  console.log(`copied ${source} -> ${target}`);
}

main().catch((error: unknown) => {
  console.error("failed to copy entry.png:", error);
  process.exit(1);
});
