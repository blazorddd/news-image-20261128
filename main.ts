// main.ts: hand in the news-image entry.
// Copies entry.png, after validating it as a PNG no larger than 1 MiB and
// no wider or taller than 1024 px, to the output directory byte for byte.
// Node 22, standard library only, no network.
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const PNG_SIGNATURE = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);
const MAX_BYTES = 1048576;
const MAX_DIMENSION = 1024;

const scriptDir = dirname(fileURLToPath(import.meta.url));
const inputPath = join(scriptDir, "entry.png");
const data = readFileSync(inputPath);

if (data.length < 33) {
  throw new Error(`entry.png is ${data.length} bytes, expected at least 33 bytes`);
}
if (data.length > MAX_BYTES) {
  throw new Error(`entry.png is ${data.length} bytes, over the 1048576 byte limit`);
}
if (!data.subarray(0, 8).equals(PNG_SIGNATURE)) {
  throw new Error("entry.png does not start with the PNG signature");
}
// PNG chunk layout: bytes 8-11 hold the first chunk length, 12-15 hold its
// type, 16-19 hold the image width and 20-23 hold the image height.
if (data.toString("ascii", 12, 16) !== "IHDR") {
  throw new Error("entry.png first chunk is not IHDR");
}
const width = data.readUInt32BE(16);
const height = data.readUInt32BE(20);
if (width < 1 || width > MAX_DIMENSION || height < 1 || height > MAX_DIMENSION) {
  throw new Error(
    `entry.png is ${width}x${height}: width and height must each be between 1 and ${MAX_DIMENSION}`
  );
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
mkdirSync(outDir, { recursive: true });
const outPath = join(outDir, "entry.png");
writeFileSync(outPath, data);
console.log(`wrote ${data.length} bytes (${width}x${height}) to ${outPath}`);
