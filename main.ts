import { mkdir, copyFile } from "node:fs/promises";
import path from "node:path";

const OUTPUT_DIR = "/output";

await mkdir(OUTPUT_DIR, { recursive: true });
await copyFile(
  path.join(import.meta.dirname, "entry.png"),
  path.join(OUTPUT_DIR, "entry.png"),
);
