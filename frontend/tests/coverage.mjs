// Run locally with Node 24 and the extracted organizer directory as argument.
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { createHash } from "node:crypto";
import assert from "node:assert/strict";
import { families, foodArt } from "../src/food.ts";
const root = process.argv[2];
const paths = readdirSync(root, { recursive: true });
function rows(file) {
  const matches = paths.filter((x) => x === file || x.endsWith("/" + file));
  assert.equal(matches.length, 1);
  return JSON.parse(readFileSync(join(root, matches[0])));
}
const restaurants = new Map(
  rows("restaurants.json").map((r) => [r.id, r.city]),
);
const cities = new Map(),
  used = new Set();
const dishes = rows("dishes.json");
assert.equal(dishes.length, 3000);
for (const dish of dishes) {
  const path = foodArt(dish).backgroundImage.match(/food\/\d+[ab]\.webp/)?.[0];
  assert.ok(path && statSync(join("public", path)).size > 0);
  const city = restaurants.get(dish.restaurant_id);
  assert.ok(city);
  if (!cities.has(city)) cities.set(city, { n: 0, paths: new Set() });
  cities.get(city).n++;
  cities.get(city).paths.add(path);
  used.add(path);
}
const files = families.flatMap((name, i) =>
  ["a", "b"].map((v) => {
    const path = "food/" + i + v + ".webp";
    const data = readFileSync(join("public", path));
    return {
      name,
      path,
      bytes: data.length,
      sha256: createHash("sha256").update(data).digest("hex"),
    };
  }),
);
assert.equal(new Set(files.map((f) => f.sha256)).size, 92);
assert.equal(cities.size, 6);
console.log(
  JSON.stringify(
    {
      source:
        "OpenAI image generation, six original 4 by 4 sheets, 23 December 2026. Illustrations for this project. No third-party photos or rights to organizer data implied.",
      mapping:
        "Exact family. Cards alternate a and b for repetitions. Isolated thumbnails use b for Special and Large.",
      bytes: files.reduce((a, f) => a + f.bytes, 0),
      rows: dishes.length,
      thumbnailAssets: used.size,
      byCity: [...cities].map(([city, { n, paths }]) => ({
        city,
        rows: n,
        thumbnailAssets: paths.size,
      })),
      files,
    },
    null,
    2,
  ),
);
