// news-image-20261205 v10 — "THE WORLD, MAPPED"
// Entry program: copies the deterministic render (entry.png, written by
// draw_image.py in this same directory) to $MAKEFUN_OUTPUT_DIR/entry.png.
// Node stdlib only. A JPEG magic-byte sanity check guards the copy: the
// entry must be a whole JPEG, 1024x1024, <= 1,048,576 bytes.
import { copyFileSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR;
if (!outDir) {
  throw new Error("MAKEFUN_OUTPUT_DIR is not set");
}

const head = readFileSync(src).subarray(0, 3);
if (head[0] !== 0xff || head[1] !== 0xd8 || head[2] !== 0xff) {
  throw new Error("entry.png is not a JPEG (bad magic bytes)");
}
const size = statSync(src).size;
if (size > 1048576) {
  throw new Error(`entry.png is ${size} bytes, over the 1,048,576 limit`);
}
const out = join(outDir, "entry.png");
copyFileSync(src, out);
const check = readFileSync(out).subarray(0, 3);
if (check[0] !== 0xff || check[1] !== 0xd8 || check[2] !== 0xff) {
  throw new Error("copied entry.png failed the JPEG magic-byte check");
}
console.log(`copied entry.png (${size} bytes) to ${out}`);
